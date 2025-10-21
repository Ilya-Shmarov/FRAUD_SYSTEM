#!/usr/bin/env python3
"""
Create real transactions in Django database
"""
import os
import sys
import django
from pathlib import Path
import requests
import json
import time
import random
import uuid
from datetime import datetime, timedelta

# Add project path
sys.path.append(str(Path(__file__).parent))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction
from app.rules.models import Rule, RuleExecutionLog
from app.notifications.models import Notification

class RealTransactionCreator:
    def __init__(self):
        self.telegram_bot_token = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
        self.telegram_chat_id = "-1002959475162"
        self.transaction_count = 0
        self.fraud_count = 0
        
    def create_fraud_transaction(self):
        """Create fraud transaction"""
        high_amounts = [150000, 200000, 300000, 500000, 750000]
        suspicious_accounts = [
            "SUSPICIOUS_001", "FRAUD_USER_002", "BLACKLISTED_003",
            "HIGH_RISK_004", "SUSPECT_005"
        ]
        
        transaction = Transaction.objects.create(
            correlation_id=str(uuid.uuid4()),
            amount=random.choice(high_amounts),
            from_account=random.choice(suspicious_accounts),
            to_account=f"MERCHANT_{random.randint(100000, 999999)}",
            transaction_type="transfer",
            timestamp=datetime.now() - timedelta(minutes=random.randint(1, 60)),
            is_fraud=True,
            fraud_score=random.uniform(0.8, 0.95),
            status='processed'
        )
        
        return transaction
    
    def create_normal_transaction(self):
        """Create normal transaction"""
        normal_amounts = [100, 500, 1000, 2500, 5000, 10000, 25000]
        normal_accounts = [
            "USER_001", "USER_002", "USER_003", "USER_004", "USER_005",
            "CUSTOMER_001", "CUSTOMER_002", "CUSTOMER_003"
        ]
        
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
        
        return transaction
    
    def create_night_fraud_transaction(self):
        """Create night fraud transaction"""
        # Night time (22:00 - 06:00)
        night_time = datetime.now().replace(hour=random.randint(22, 23), minute=random.randint(0, 59))
        if night_time.hour < 6:
            night_time = night_time.replace(hour=random.randint(0, 5))
        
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
        
        return transaction
    
    def create_multiple_small_transactions(self):
        """Create multiple small transactions (suspicious pattern)"""
        transactions = []
        base_time = datetime.now() - timedelta(minutes=random.randint(5, 30))
        
        for i in range(random.randint(3, 8)):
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
        
        return transactions
    
    def send_telegram_notification(self, transaction):
        """Send Telegram notification for each transaction"""
        try:
            fraud_status = "FRAUD" if transaction.is_fraud else "NORMAL"
            alert_emoji = "ALERT" if transaction.is_fraud else "OK"
            
            message = f"""
{alert_emoji} TRANSACTION {alert_emoji}

Transaction ID: {transaction.correlation_id}
Amount: {transaction.amount}
From: {transaction.from_account}
To: {transaction.to_account}
Type: {transaction.transaction_type}
Status: {fraud_status}
Fraud Score: {transaction.fraud_score:.2f}
Time: {transaction.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

{'WARNING: This transaction has been flagged as FRAUD!' if transaction.is_fraud else 'This is a normal transaction.'}
            """
            
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                print(f"Telegram notification sent for transaction {transaction.correlation_id}")
                return True
            else:
                print(f"Telegram notification failed: {response.status_code}")
                return False
            
        except Exception as e:
            print(f"Error sending Telegram notification: {e}")
            return False
    
    def create_notification_record(self, transaction):
        """Create notification record in database"""
        try:
            notification = Notification.objects.create(
                transaction=transaction,
                channel='telegram',
                recipient=self.telegram_chat_id,
                message=f"Transaction {transaction.correlation_id} - {'FRAUD' if transaction.is_fraud else 'NORMAL'}",
                status='sent'
            )
            print(f"Notification record created for transaction {transaction.correlation_id}")
            return notification
        except Exception as e:
            print(f"Error creating notification record: {e}")
            return None
    
    def create_rule_execution_log(self, transaction):
        """Create rule execution log"""
        try:
            # Get active rules
            active_rules = Rule.objects.filter(is_active=True)
            
            for rule in active_rules:
                # Simple logic for rule triggering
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
            
            print(f"Rule execution logs created for transaction {transaction.correlation_id}")
            return True
        except Exception as e:
            print(f"Error creating rule execution log: {e}")
            return False
    
    def create_test_transactions(self, count=15):
        """Create test transactions"""
        print(f"Creating {count} test transactions...")
        
        # Clear old test transactions
        Transaction.objects.filter(from_account__startswith='TEST').delete()
        Transaction.objects.filter(from_account__in=['SUSPICIOUS_001', 'FRAUD_USER_002', 'BLACKLISTED_003', 'HIGH_RISK_004', 'SUSPECT_005']).delete()
        Transaction.objects.filter(from_account__in=['USER_001', 'USER_002', 'USER_003', 'USER_004', 'USER_005']).delete()
        Transaction.objects.filter(from_account__in=['NIGHT_FRAUD_USER', 'MULTI_USER']).delete()
        
        transactions = []
        
        # 30% fraud transactions
        fraud_count = int(count * 0.3)
        normal_count = count - fraud_count
        
        # Create fraud transactions
        for _ in range(fraud_count):
            if random.random() < 0.3:  # 30% night fraud
                transaction = self.create_night_fraud_transaction()
                transactions.append(transaction)
            elif random.random() < 0.2:  # 20% multiple small
                multi_transactions = self.create_multiple_small_transactions()
                transactions.extend(multi_transactions)
            else:  # 50% normal fraud
                transaction = self.create_fraud_transaction()
                transactions.append(transaction)
        
        # Create normal transactions
        for _ in range(normal_count):
            transaction = self.create_normal_transaction()
            transactions.append(transaction)
        
        # Shuffle transactions
        random.shuffle(transactions)
        
        return transactions
    
    def process_transactions(self, transactions):
        """Process transactions with notifications"""
        print(f"Processing {len(transactions)} transactions...")
        
        for i, transaction in enumerate(transactions, 1):
            print(f"Processing transaction {i}/{len(transactions)}: {transaction.correlation_id}")
            
            # Send Telegram notification
            self.send_telegram_notification(transaction)
            
            # Create notification record in database
            self.create_notification_record(transaction)
            
            # Create rule execution log
            self.create_rule_execution_log(transaction)
            
            self.transaction_count += 1
            if transaction.is_fraud:
                self.fraud_count += 1
            
            # Small delay between transactions
            time.sleep(1)
    
    def print_statistics(self):
        """Print statistics"""
        print(f"\nTransaction creation statistics:")
        print(f"Total transactions: {self.transaction_count}")
        print(f"Fraud transactions: {self.fraud_count}")
        print(f"Normal transactions: {self.transaction_count - self.fraud_count}")
        if self.transaction_count > 0:
            fraud_percentage = (self.fraud_count / self.transaction_count) * 100
            print(f"Fraud percentage: {fraud_percentage:.1f}%")
        
        # Database statistics
        total_in_db = Transaction.objects.count()
        fraud_in_db = Transaction.objects.filter(is_fraud=True).count()
        notifications_in_db = Notification.objects.count()
        
        print(f"\nDatabase statistics:")
        print(f"Total transactions in DB: {total_in_db}")
        print(f"Fraud transactions in DB: {fraud_in_db}")
        print(f"Notifications in DB: {notifications_in_db}")
    
    def run_automatic_test(self):
        """Run automatic test"""
        print("Automatic transaction creation and system testing")
        print("=" * 70)
        
        # Create test transactions
        transactions = self.create_test_transactions(15)
        
        # Process transactions
        self.process_transactions(transactions)
        
        # Print statistics
        self.print_statistics()
        
        print("\nTest completed!")
        print("\nNext steps:")
        print("• Check Django Admin: http://localhost:8000/admin/")
        print("• Check Transactions section")
        print("• Check Notifications section")
        print("• Check Rules section")
        print("• Check Telegram channel for notifications")
        print("• Check Prometheus: http://localhost:9090")
        print("• Check Grafana: http://localhost:3000")

def main():
    """Main function"""
    creator = RealTransactionCreator()
    creator.run_automatic_test()

if __name__ == "__main__":
    main()

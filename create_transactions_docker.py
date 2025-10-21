#!/usr/bin/env python3
"""
Create transactions through Docker container
"""
import requests
import json
import time
import random
import uuid
from datetime import datetime, timedelta

class DockerTransactionCreator:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.telegram_bot_token = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
        self.telegram_chat_id = "-1002959475162"
        self.transaction_count = 0
        self.fraud_count = 0
        
    def create_fraud_transaction_data(self):
        """Create fraud transaction data"""
        high_amounts = [150000, 200000, 300000, 500000, 750000]
        suspicious_accounts = [
            "SUSPICIOUS_001", "FRAUD_USER_002", "BLACKLISTED_003",
            "HIGH_RISK_004", "SUSPECT_005"
        ]
        
        return {
            "correlation_id": str(uuid.uuid4()),
            "amount": random.choice(high_amounts),
            "from_account": random.choice(suspicious_accounts),
            "to_account": f"MERCHANT_{random.randint(100000, 999999)}",
            "transaction_type": "transfer",
            "timestamp": (datetime.now() - timedelta(minutes=random.randint(1, 60))).isoformat()
        }
    
    def create_normal_transaction_data(self):
        """Create normal transaction data"""
        normal_amounts = [100, 500, 1000, 2500, 5000, 10000, 25000]
        normal_accounts = [
            "USER_001", "USER_002", "USER_003", "USER_004", "USER_005",
            "CUSTOMER_001", "CUSTOMER_002", "CUSTOMER_003"
        ]
        
        return {
            "correlation_id": str(uuid.uuid4()),
            "amount": random.choice(normal_amounts),
            "from_account": random.choice(normal_accounts),
            "to_account": f"MERCHANT_{random.randint(100000, 999999)}",
            "transaction_type": "payment",
            "timestamp": (datetime.now() - timedelta(minutes=random.randint(1, 60))).isoformat()
        }
    
    def create_night_fraud_transaction_data(self):
        """Create night fraud transaction data"""
        # Night time (22:00 - 06:00)
        night_time = datetime.now().replace(hour=random.randint(22, 23), minute=random.randint(0, 59))
        if night_time.hour < 6:
            night_time = night_time.replace(hour=random.randint(0, 5))
        
        return {
            "correlation_id": str(uuid.uuid4()),
            "amount": random.choice([75000, 100000, 125000, 150000]),
            "from_account": "NIGHT_FRAUD_USER",
            "to_account": f"MERCHANT_{random.randint(100000, 999999)}",
            "transaction_type": "transfer",
            "timestamp": night_time.isoformat()
        }
    
    def create_multiple_small_transactions_data(self):
        """Create multiple small transactions data"""
        transactions = []
        base_time = datetime.now() - timedelta(minutes=random.randint(5, 30))
        
        for i in range(random.randint(3, 8)):
            transaction = {
                "correlation_id": str(uuid.uuid4()),
                "amount": random.randint(100, 1000),
                "from_account": "MULTI_USER",
                "to_account": f"MERCHANT_{random.randint(100000, 999999)}",
                "transaction_type": "payment",
                "timestamp": (base_time + timedelta(minutes=i*2)).isoformat()
            }
            transactions.append(transaction)
        
        return transactions
    
    def send_transaction(self, transaction_data):
        """Send transaction to Django API"""
        try:
            response = requests.post(
                f"{self.base_url}/api/transactions",
                json=transaction_data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                self.transaction_count += 1
                
                if result.get('is_fraud', False):
                    self.fraud_count += 1
                    self.send_telegram_notification(transaction_data, result)
                
                print(f"OK: Transaction {transaction_data['correlation_id']}: {transaction_data['amount']} - {'FRAUD' if result.get('is_fraud') else 'NORMAL'}")
                return True
            else:
                print(f"ERROR: Transaction {transaction_data['correlation_id']}: {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"ERROR: Sending transaction {transaction_data['correlation_id']}: {e}")
            return False
    
    def send_telegram_notification(self, transaction_data, result):
        """Send Telegram notification for fraud transaction"""
        try:
            fraud_status = "FRAUD" if result.get('is_fraud') else "NORMAL"
            alert_emoji = "ALERT" if result.get('is_fraud') else "OK"
            
            message = f"""
{alert_emoji} TRANSACTION {alert_emoji}

Transaction ID: {transaction_data['correlation_id']}
Amount: {transaction_data['amount']}
From: {transaction_data['from_account']}
To: {transaction_data['to_account']}
Type: {transaction_data['transaction_type']}
Status: {fraud_status}
Fraud Score: {result.get('fraud_score', 0):.2f}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{'WARNING: This transaction has been flagged as FRAUD!' if result.get('is_fraud') else 'This is a normal transaction.'}
            """
            
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                print(f"Telegram notification sent for transaction {transaction_data['correlation_id']}")
                return True
            else:
                print(f"Telegram notification failed: {response.status_code}")
                return False
            
        except Exception as e:
            print(f"Error sending Telegram notification: {e}")
            return False
    
    def create_test_transactions(self, count=15):
        """Create test transactions"""
        print(f"Creating {count} test transactions...")
        
        transactions = []
        
        # 30% fraud transactions
        fraud_count = int(count * 0.3)
        normal_count = count - fraud_count
        
        # Create fraud transactions
        for _ in range(fraud_count):
            if random.random() < 0.3:  # 30% night fraud
                transaction = self.create_night_fraud_transaction_data()
                transactions.append(transaction)
            elif random.random() < 0.2:  # 20% multiple small
                multi_transactions = self.create_multiple_small_transactions_data()
                transactions.extend(multi_transactions)
            else:  # 50% normal fraud
                transaction = self.create_fraud_transaction_data()
                transactions.append(transaction)
        
        # Create normal transactions
        for _ in range(normal_count):
            transaction = self.create_normal_transaction_data()
            transactions.append(transaction)
        
        # Shuffle transactions
        random.shuffle(transactions)
        
        return transactions
    
    def process_transactions(self, transactions):
        """Process transactions with notifications"""
        print(f"Processing {len(transactions)} transactions...")
        
        for i, transaction in enumerate(transactions, 1):
            print(f"Processing transaction {i}/{len(transactions)}: {transaction['correlation_id']}")
            
            # Send transaction
            self.send_transaction(transaction)
            
            # Small delay between transactions
            time.sleep(1)
    
    def print_statistics(self):
        """Print statistics"""
        print(f"\nTransaction processing statistics:")
        print(f"Total transactions: {self.transaction_count}")
        print(f"Fraud transactions: {self.fraud_count}")
        print(f"Normal transactions: {self.transaction_count - self.fraud_count}")
        if self.transaction_count > 0:
            fraud_percentage = (self.fraud_count / self.transaction_count) * 100
            print(f"Fraud percentage: {fraud_percentage:.1f}%")
    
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
    creator = DockerTransactionCreator()
    creator.run_automatic_test()

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Automatic system testing with transaction generation
"""
import requests
import json
import time
import random
import uuid
from datetime import datetime, timedelta

class AutoSystemTester:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.telegram_bot_token = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
        self.telegram_chat_id = "-1002959475162"
        self.transaction_count = 0
        self.fraud_count = 0
        
    def generate_transaction_id(self):
        """Generate unique transaction ID"""
        return str(uuid.uuid4())
    
    def generate_account_number(self, prefix="ACC"):
        """Generate account number"""
        return f"{prefix}{random.randint(100000, 999999)}"
    
    def generate_fraud_transaction(self):
        """Generate fraud transaction"""
        high_amounts = [150000, 200000, 300000, 500000, 750000]
        suspicious_accounts = [
            "SUSPICIOUS_001", "FRAUD_USER_002", "BLACKLISTED_003",
            "HIGH_RISK_004", "SUSPECT_005"
        ]
        
        return {
            "correlation_id": self.generate_transaction_id(),
            "amount": random.choice(high_amounts),
            "from_account": random.choice(suspicious_accounts),
            "to_account": self.generate_account_number("MERCHANT"),
            "transaction_type": "transfer",
            "timestamp": (datetime.now() - timedelta(minutes=random.randint(1, 60))).isoformat()
        }
    
    def generate_normal_transaction(self):
        """Generate normal transaction"""
        normal_amounts = [100, 500, 1000, 2500, 5000, 10000, 25000]
        normal_accounts = [
            "USER_001", "USER_002", "USER_003", "USER_004", "USER_005",
            "CUSTOMER_001", "CUSTOMER_002", "CUSTOMER_003"
        ]
        
        return {
            "correlation_id": self.generate_transaction_id(),
            "amount": random.choice(normal_amounts),
            "from_account": random.choice(normal_accounts),
            "to_account": self.generate_account_number("MERCHANT"),
            "transaction_type": "payment",
            "timestamp": (datetime.now() - timedelta(minutes=random.randint(1, 60))).isoformat()
        }
    
    def send_transaction(self, transaction):
        """Send transaction to system"""
        try:
            response = requests.post(
                f"{self.base_url}/api/transactions",
                json=transaction,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                self.transaction_count += 1
                
                if result.get('is_fraud', False):
                    self.fraud_count += 1
                    self.send_fraud_notification(transaction, result)
                
                print(f"OK: Transaction {transaction['correlation_id']}: {transaction['amount']} - {'FRAUD' if result.get('is_fraud') else 'NORMAL'}")
                return True
            else:
                print(f"ERROR: Transaction {transaction['correlation_id']}: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"ERROR: Sending transaction {transaction['correlation_id']}: {e}")
            return False
    
    def send_fraud_notification(self, transaction, result):
        """Send fraud notification to Telegram"""
        try:
            message = f"""
FRAUD ALERT

Transaction ID: {transaction['correlation_id']}
Amount: {transaction['amount']}
From: {transaction['from_account']}
To: {transaction['to_account']}
Type: {transaction['transaction_type']}
Fraud Score: {result.get('fraud_score', 0)}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

This transaction has been flagged as FRAUD!
            """
            
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                print(f"Telegram notification sent for transaction {transaction['correlation_id']}")
            
        except Exception as e:
            print(f"ERROR: Sending notification: {e}")
    
    def test_system_health(self):
        """Test system health"""
        print("Checking system health...")
        
        # Check Django
        try:
            response = requests.get(f"{self.base_url}/metrics", timeout=5)
            if response.status_code == 200:
                print("OK: Django metrics working")
            else:
                print(f"ERROR: Django metrics - HTTP {response.status_code}")
        except Exception as e:
            print(f"ERROR: Django metrics - {e}")
        
        # Check Prometheus
        try:
            response = requests.get("http://localhost:9090/api/v1/query?query=fraud_detection_transactions_total", timeout=5)
            if response.status_code == 200:
                data = response.json()
                result = data.get('data', {}).get('result', [])
                if result:
                    value = result[0].get('value', [1, '0'])[1]
                    print(f"OK: Prometheus working (transactions: {value})")
                else:
                    print("ERROR: Prometheus - no data")
            else:
                print(f"ERROR: Prometheus - HTTP {response.status_code}")
        except Exception as e:
            print(f"ERROR: Prometheus - {e}")
        
        # Check Grafana
        try:
            response = requests.get("http://localhost:3000/api/health", timeout=5)
            if response.status_code == 200:
                print("OK: Grafana working")
            else:
                print(f"ERROR: Grafana - HTTP {response.status_code}")
        except Exception as e:
            print(f"ERROR: Grafana - {e}")
    
    def generate_test_transactions(self, count=15):
        """Generate test transactions"""
        print(f"Generating {count} test transactions...")
        
        transactions = []
        
        # 30% fraud transactions
        fraud_count = int(count * 0.3)
        normal_count = count - fraud_count
        
        # Generate fraud transactions
        for _ in range(fraud_count):
            transactions.append(self.generate_fraud_transaction())
        
        # Generate normal transactions
        for _ in range(normal_count):
            transactions.append(self.generate_normal_transaction())
        
        # Shuffle transactions
        random.shuffle(transactions)
        
        return transactions
    
    def run_automatic_test(self):
        """Run automatic system test"""
        print("Automatic system testing with transaction generation")
        print("=" * 70)
        
        # Check system health
        self.test_system_health()
        
        print("\nGenerating test transactions...")
        
        # Generate test transactions
        transactions = self.generate_test_transactions(15)
        
        # Send transactions
        for i, transaction in enumerate(transactions, 1):
            print(f"Sending transaction {i}/{len(transactions)}: {transaction['correlation_id']}")
            self.send_transaction(transaction)
            time.sleep(1)  # Delay between transactions
        
        # Print statistics
        print(f"\nTest statistics:")
        print(f"Total transactions: {self.transaction_count}")
        print(f"Fraud transactions: {self.fraud_count}")
        print(f"Normal transactions: {self.transaction_count - self.fraud_count}")
        if self.transaction_count > 0:
            fraud_percentage = (self.fraud_count / self.transaction_count) * 100
            print(f"Fraud percentage: {fraud_percentage:.1f}%")
        
        # Wait a bit for metrics to update
        print("\nWaiting for metrics to update...")
        time.sleep(5)
        
        # Check updated metrics
        print("\nChecking updated metrics...")
        try:
            response = requests.get("http://localhost:9090/api/v1/query?query=fraud_detection_transactions_total", timeout=5)
            if response.status_code == 200:
                data = response.json()
                result = data.get('data', {}).get('result', [])
                if result:
                    value = result[0].get('value', [1, '0'])[1]
                    print(f"Updated Prometheus metrics - Total transactions: {value}")
        except Exception as e:
            print(f"ERROR: Checking updated metrics - {e}")
        
        print("\nTest completed!")
        print("\nNext steps:")
        print("• Check Prometheus: http://localhost:9090")
        print("• Check Grafana: http://localhost:3000")
        print("• Check Telegram channel for notifications")
        print("• Check Django Admin: http://localhost:8000/admin/")

def main():
    """Main function"""
    tester = AutoSystemTester()
    tester.run_automatic_test()

if __name__ == "__main__":
    main()

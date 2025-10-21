#!/usr/bin/env python3
"""
Simple transaction generator for monitoring system testing
"""
import requests
import json
import time
import random
import uuid
from datetime import datetime, timedelta

class TransactionGenerator:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.telegram_bot_token = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
        self.telegram_chat_id = "-1002959475162"
        self.transaction_count = 0
        self.fraud_count = 0
        self.running = False
        
    def generate_transaction_id(self):
        """Generate unique transaction ID"""
        return str(uuid.uuid4())
    
    def generate_account_number(self, prefix="ACC"):
        """Generate account number"""
        return f"{prefix}{random.randint(100000, 999999)}"
    
    def generate_fraud_transaction(self):
        """Generate fraud transaction"""
        transaction_types = ["transfer", "payment", "withdrawal"]
        
        # High amounts for fraud
        high_amounts = [150000, 200000, 300000, 500000, 750000]
        
        # Suspicious accounts
        suspicious_accounts = [
            "SUSPICIOUS_001", "FRAUD_USER_002", "BLACKLISTED_003",
            "HIGH_RISK_004", "SUSPECT_005"
        ]
        
        return {
            "correlation_id": self.generate_transaction_id(),
            "amount": random.choice(high_amounts),
            "from_account": random.choice(suspicious_accounts),
            "to_account": self.generate_account_number("MERCHANT"),
            "transaction_type": random.choice(transaction_types),
            "timestamp": (datetime.now() - timedelta(minutes=random.randint(1, 60))).isoformat()
        }
    
    def generate_normal_transaction(self):
        """Generate normal transaction"""
        transaction_types = ["transfer", "payment", "withdrawal", "deposit"]
        
        # Normal amounts
        normal_amounts = [100, 500, 1000, 2500, 5000, 10000, 25000]
        
        # Normal users
        normal_accounts = [
            "USER_001", "USER_002", "USER_003", "USER_004", "USER_005",
            "CUSTOMER_001", "CUSTOMER_002", "CUSTOMER_003"
        ]
        
        return {
            "correlation_id": self.generate_transaction_id(),
            "amount": random.choice(normal_amounts),
            "from_account": random.choice(normal_accounts),
            "to_account": self.generate_account_number("MERCHANT"),
            "transaction_type": random.choice(transaction_types),
            "timestamp": (datetime.now() - timedelta(minutes=random.randint(1, 60))).isoformat()
        }
    
    def generate_night_fraud_transaction(self):
        """Generate night fraud transaction"""
        # Night time (22:00 - 06:00)
        night_time = datetime.now().replace(hour=random.randint(22, 23), minute=random.randint(0, 59))
        if night_time.hour < 6:
            night_time = night_time.replace(hour=random.randint(0, 5))
        
        return {
            "correlation_id": self.generate_transaction_id(),
            "amount": random.choice([75000, 100000, 125000, 150000]),
            "from_account": "NIGHT_FRAUD_USER",
            "to_account": self.generate_account_number("MERCHANT"),
            "transaction_type": "transfer",
            "timestamp": night_time.isoformat()
        }
    
    def generate_multiple_small_transactions(self):
        """Generate multiple small transactions (suspicious pattern)"""
        transactions = []
        base_time = datetime.now() - timedelta(minutes=random.randint(5, 30))
        
        for i in range(random.randint(3, 8)):
            transaction = {
                "correlation_id": self.generate_transaction_id(),
                "amount": random.randint(100, 1000),
                "from_account": "MULTI_USER",
                "to_account": self.generate_account_number("MERCHANT"),
                "transaction_type": "payment",
                "timestamp": (base_time + timedelta(minutes=i*2)).isoformat()
            }
            transactions.append(transaction)
        
        return transactions
    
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
                
                # Check if transaction is fraud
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
    
    def generate_batch_transactions(self, count=10):
        """Generate batch of transactions"""
        print(f"Generating {count} transactions...")
        
        transactions = []
        
        # 20% fraud transactions
        fraud_count = int(count * 0.2)
        normal_count = count - fraud_count
        
        # Generate fraud transactions
        for _ in range(fraud_count):
            if random.random() < 0.3:  # 30% night fraud
                transactions.append(self.generate_night_fraud_transaction())
            elif random.random() < 0.2:  # 20% multiple small
                transactions.extend(self.generate_multiple_small_transactions())
            else:  # 50% normal fraud
                transactions.append(self.generate_fraud_transaction())
        
        # Generate normal transactions
        for _ in range(normal_count):
            transactions.append(self.generate_normal_transaction())
        
        # Shuffle transactions
        random.shuffle(transactions)
        
        return transactions
    
    def run_continuous_generation(self, interval=5, duration=60):
        """Continuous transaction generation"""
        print(f"Starting continuous generation")
        print(f"Interval: {interval} seconds")
        print(f"Duration: {duration} seconds")
        print("Press Ctrl+C to stop")
        
        self.running = True
        start_time = time.time()
        
        try:
            while self.running and (time.time() - start_time) < duration:
                # Generate 1-3 transactions at a time
                batch_size = random.randint(1, 3)
                transactions = self.generate_batch_transactions(batch_size)
                
                for transaction in transactions:
                    if not self.running:
                        break
                    self.send_transaction(transaction)
                    time.sleep(0.5)  # Small delay between transactions
                
                # Wait until next cycle
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("Stopping transaction generation...")
            self.running = False
        
        self.print_statistics()
    
    def run_batch_generation(self, count=20):
        """Generate batch of transactions"""
        print(f"Generating batch of {count} transactions...")
        
        transactions = self.generate_batch_transactions(count)
        
        for i, transaction in enumerate(transactions, 1):
            print(f"Sending transaction {i}/{len(transactions)}: {transaction['correlation_id']}")
            self.send_transaction(transaction)
            time.sleep(1)  # Delay between transactions
        
        self.print_statistics()
    
    def print_statistics(self):
        """Print statistics"""
        print(f"Generation statistics:")
        print(f"Total transactions: {self.transaction_count}")
        print(f"Fraud transactions: {self.fraud_count}")
        print(f"Normal transactions: {self.transaction_count - self.fraud_count}")
        if self.transaction_count > 0:
            fraud_percentage = (self.fraud_count / self.transaction_count) * 100
            print(f"Fraud percentage: {fraud_percentage:.1f}%")
    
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

def main():
    """Main function"""
    generator = TransactionGenerator()
    
    print("Transaction generator for monitoring system testing")
    print("=" * 70)
    
    # Check system health
    generator.test_system_health()
    
    print("\nAvailable modes:")
    print("1. Batch generation (20 transactions)")
    print("2. Continuous generation (5 sec interval, 60 sec)")
    print("3. Intensive generation (1 sec interval, 30 sec)")
    print("4. System check only")
    
    try:
        choice = input("\nSelect mode (1-4): ").strip()
        
        if choice == "1":
            generator.run_batch_generation(20)
        elif choice == "2":
            generator.run_continuous_generation(5, 60)
        elif choice == "3":
            generator.run_continuous_generation(1, 30)
        elif choice == "4":
            print("System check completed")
        else:
            print("Invalid choice")
            return
        
        print("\nTesting completed!")
        print("\nNext steps:")
        print("• Check Prometheus: http://localhost:9090")
        print("• Check Grafana: http://localhost:3000")
        print("• Check Telegram channel for notifications")
        print("• Check Django Admin: http://localhost:8000/admin/")
        
    except KeyboardInterrupt:
        print("\nProgram stopped by user")
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    main()

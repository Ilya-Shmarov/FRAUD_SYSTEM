#!/usr/bin/env python3
"""
Генератор транзакций для тестирования системы мониторинга
"""
import requests
import json
import time
import random
import uuid
from datetime import datetime, timedelta
import threading

class TransactionGenerator:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.telegram_bot_token = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
        self.telegram_chat_id = "-1002959475162"
        self.transaction_count = 0
        self.fraud_count = 0
        self.running = False
        
    def generate_transaction_id(self):
        """Генерация уникального ID транзакции"""
        return str(uuid.uuid4())
    
    def generate_account_number(self, prefix="ACC"):
        """Генерация номера счета"""
        return f"{prefix}{random.randint(100000, 999999)}"
    
    def generate_fraud_transaction(self):
        """Генерация мошеннической транзакции"""
        transaction_types = ["transfer", "payment", "withdrawal"]
        
        # Высокие суммы для мошенничества
        high_amounts = [150000, 200000, 300000, 500000, 750000]
        
        # Подозрительные аккаунты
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
        """Генерация обычной транзакции"""
        transaction_types = ["transfer", "payment", "withdrawal", "deposit"]
        
        # Нормальные суммы
        normal_amounts = [100, 500, 1000, 2500, 5000, 10000, 25000]
        
        # Обычные пользователи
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
        """Генерация мошеннической транзакции в ночное время"""
        # Ночное время (22:00 - 06:00)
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
        """Генерация множественных мелких транзакций (подозрительный паттерн)"""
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
        """Отправка транзакции в систему"""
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
                
                # Проверяем, является ли транзакция мошеннической
                if result.get('is_fraud', False):
                    self.fraud_count += 1
                    self.send_fraud_notification(transaction, result)
                
                print(f"✅ Транзакция {transaction['correlation_id']}: {transaction['amount']} - {'FRAUD' if result.get('is_fraud') else 'NORMAL'}")
                return True
            else:
                print(f"❌ Ошибка транзакции {transaction['correlation_id']}: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка отправки транзакции {transaction['correlation_id']}: {e}")
            return False
    
    def send_fraud_notification(self, transaction, result):
        """Отправка уведомления о мошенничестве в Telegram"""
        try:
            message = f"""
🚨 FRAUD ALERT 🚨

Transaction ID: {transaction['correlation_id']}
Amount: {transaction['amount']}
From: {transaction['from_account']}
To: {transaction['to_account']}
Type: {transaction['transaction_type']}
Fraud Score: {result.get('fraud_score', 0)}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

⚠️ This transaction has been flagged as FRAUD!
            """
            
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                print(f"📱 Уведомление отправлено в Telegram для транзакции {transaction['correlation_id']}")
            
        except Exception as e:
            print(f"❌ Ошибка отправки уведомления: {e}")
    
    def generate_batch_transactions(self, count=10):
        """Генерация пакета транзакций"""
        print(f"\n📊 Генерация {count} транзакций...")
        
        transactions = []
        
        # 20% мошеннических транзакций
        fraud_count = int(count * 0.2)
        normal_count = count - fraud_count
        
        # Генерируем мошеннические транзакции
        for _ in range(fraud_count):
            if random.random() < 0.3:  # 30% ночных мошеннических
                transactions.append(self.generate_night_fraud_transaction())
            elif random.random() < 0.2:  # 20% множественных мелких
                transactions.extend(self.generate_multiple_small_transactions())
            else:  # 50% обычных мошеннических
                transactions.append(self.generate_fraud_transaction())
        
        # Генерируем обычные транзакции
        for _ in range(normal_count):
            transactions.append(self.generate_normal_transaction())
        
        # Перемешиваем транзакции
        random.shuffle(transactions)
        
        return transactions
    
    def run_continuous_generation(self, interval=5, duration=60):
        """Непрерывная генерация транзакций"""
        print(f"\n🔄 Запуск непрерывной генерации транзакций")
        print(f"   Интервал: {interval} секунд")
        print(f"   Длительность: {duration} секунд")
        print("   Нажмите Ctrl+C для остановки")
        
        self.running = True
        start_time = time.time()
        
        try:
            while self.running and (time.time() - start_time) < duration:
                # Генерируем 1-3 транзакции за раз
                batch_size = random.randint(1, 3)
                transactions = self.generate_batch_transactions(batch_size)
                
                for transaction in transactions:
                    if not self.running:
                        break
                    self.send_transaction(transaction)
                    time.sleep(0.5)  # Небольшая задержка между транзакциями
                
                # Ожидание до следующего цикла
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n⏹️  Остановка генерации транзакций...")
            self.running = False
        
        self.print_statistics()
    
    def run_batch_generation(self, count=20):
        """Генерация пакета транзакций"""
        print(f"\n📦 Генерация пакета из {count} транзакций...")
        
        transactions = self.generate_batch_transactions(count)
        
        for i, transaction in enumerate(transactions, 1):
            print(f"📤 Отправка транзакции {i}/{len(transactions)}: {transaction['correlation_id']}")
            self.send_transaction(transaction)
            time.sleep(1)  # Задержка между транзакциями
        
        self.print_statistics()
    
    def print_statistics(self):
        """Вывод статистики"""
        print(f"\n📊 Статистика генерации:")
        print(f"   Всего транзакций: {self.transaction_count}")
        print(f"   Мошеннических: {self.fraud_count}")
        print(f"   Обычных: {self.transaction_count - self.fraud_count}")
        if self.transaction_count > 0:
            fraud_percentage = (self.fraud_count / self.transaction_count) * 100
            print(f"   Процент мошенничества: {fraud_percentage:.1f}%")
    
    def test_system_health(self):
        """Тестирование здоровья системы"""
        print("\n🔍 Проверка здоровья системы...")
        
        # Проверяем Django
        try:
            response = requests.get(f"{self.base_url}/metrics", timeout=5)
            if response.status_code == 200:
                print("✅ Django метрики: OK")
            else:
                print(f"❌ Django метрики: HTTP {response.status_code}")
        except Exception as e:
            print(f"❌ Django метрики: {e}")
        
        # Проверяем Prometheus
        try:
            response = requests.get("http://localhost:9090/api/v1/query?query=fraud_detection_transactions_total", timeout=5)
            if response.status_code == 200:
                data = response.json()
                result = data.get('data', {}).get('result', [])
                if result:
                    value = result[0].get('value', [1, '0'])[1]
                    print(f"✅ Prometheus: OK (транзакций: {value})")
                else:
                    print("❌ Prometheus: Нет данных")
            else:
                print(f"❌ Prometheus: HTTP {response.status_code}")
        except Exception as e:
            print(f"❌ Prometheus: {e}")
        
        # Проверяем Grafana
        try:
            response = requests.get("http://localhost:3000/api/health", timeout=5)
            if response.status_code == 200:
                print("✅ Grafana: OK")
            else:
                print(f"❌ Grafana: HTTP {response.status_code}")
        except Exception as e:
            print(f"❌ Grafana: {e}")

def main():
    """Главная функция"""
    generator = TransactionGenerator()
    
    print("🚀 Генератор транзакций для тестирования системы мониторинга")
    print("=" * 70)
    
    # Проверяем здоровье системы
    generator.test_system_health()
    
    print("\n📋 Доступные режимы:")
    print("1. Пакетная генерация (20 транзакций)")
    print("2. Непрерывная генерация (5 сек интервал, 60 сек)")
    print("3. Интенсивная генерация (1 сек интервал, 30 сек)")
    print("4. Только проверка системы")
    
    try:
        choice = input("\nВыберите режим (1-4): ").strip()
        
        if choice == "1":
            generator.run_batch_generation(20)
        elif choice == "2":
            generator.run_continuous_generation(5, 60)
        elif choice == "3":
            generator.run_continuous_generation(1, 30)
        elif choice == "4":
            print("✅ Проверка системы завершена")
        else:
            print("❌ Неверный выбор")
            return
        
        print("\n🎉 Тестирование завершено!")
        print("\n📋 Следующие шаги:")
        print("• Проверьте Prometheus: http://localhost:9090")
        print("• Проверьте Grafana: http://localhost:3000")
        print("• Проверьте Telegram канал на уведомления")
        print("• Проверьте Django Admin: http://localhost:8000/admin/")
        
    except KeyboardInterrupt:
        print("\n⏹️  Программа остановлена пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")

if __name__ == "__main__":
    main()

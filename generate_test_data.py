#!/usr/bin/env python3
"""
Генерация тестовых данных для системы мониторинга
"""
import os
import sys
import django
import random
from datetime import datetime, timedelta
from pathlib import Path

# Добавляем путь к проекту
sys.path.append(str(Path(__file__).parent))

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction
from app.rules.models import Rule
from app.rules.engine import RuleEngine

def create_test_transactions():
    """Создание тестовых транзакций"""
    print("💳 Создание тестовых транзакций...")
    
    # Очищаем существующие транзакции
    Transaction.objects.all().delete()
    
    # Генерируем тестовые данные
    accounts = [
        "user_001", "user_002", "user_003", "user_004", "user_005",
        "merchant_001", "merchant_002", "merchant_003",
        "suspicious_user", "fraud_user"
    ]
    
    transaction_types = ["transfer", "payment", "withdrawal", "deposit"]
    statuses = ["pending", "processed", "fraud", "blocked"]
    
    transactions = []
    
    for i in range(100):  # Создаем 100 транзакций
        # Случайные данные
        from_account = random.choice(accounts)
        to_account = random.choice([acc for acc in accounts if acc != from_account])
        amount = round(random.uniform(10, 10000), 2)
        
        # Определяем статус на основе суммы и аккаунтов
        is_fraud = False
        status = "processed"
        
        if amount > 5000:  # Высокая сумма
            is_fraud = random.choice([True, False])
            status = "fraud" if is_fraud else "processed"
        elif from_account in ["suspicious_user", "fraud_user"]:
            is_fraud = True
            status = "fraud"
        elif amount < 100:
            status = "processed"
        else:
            status = random.choice(["processed", "pending"])
        
        # Fraud score
        fraud_score = 0.0
        if is_fraud:
            fraud_score = round(random.uniform(0.7, 1.0), 3)
        else:
            fraud_score = round(random.uniform(0.0, 0.3), 3)
        
        # Время транзакции (последние 7 дней)
        days_ago = random.randint(0, 7)
        hours_ago = random.randint(0, 23)
        minutes_ago = random.randint(0, 59)
        
        timestamp = datetime.now() - timedelta(
            days=days_ago,
            hours=hours_ago,
            minutes=minutes_ago
        )
        
        transaction = Transaction.objects.create(
            correlation_id=f"test-{i:03d}",
            amount=amount,
            from_account=from_account,
            to_account=to_account,
            transaction_type=random.choice(transaction_types),
            timestamp=timestamp,
            status=status,
            is_fraud=is_fraud,
            fraud_score=fraud_score,
            metadata={
                "test_data": True,
                "generated_at": datetime.now().isoformat(),
                "risk_factors": random.sample([
                    "high_amount", "suspicious_account", "unusual_time", 
                    "new_merchant", "international_transfer"
                ], random.randint(0, 3))
            }
        )
        
        transactions.append(transaction)
    
    print(f"✅ Создано {len(transactions)} тестовых транзакций")
    
    # Статистика
    total_amount = sum(t.amount for t in transactions)
    fraud_count = sum(1 for t in transactions if t.is_fraud)
    fraud_amount = sum(t.amount for t in transactions if t.is_fraud)
    
    print(f"📊 Статистика:")
    print(f"   Общая сумма: {total_amount:,.2f}")
    print(f"   Мошеннических: {fraud_count} ({fraud_count/len(transactions)*100:.1f}%)")
    print(f"   Сумма мошеннических: {fraud_amount:,.2f}")
    
    return transactions

def create_test_rules():
    """Создание тестовых правил"""
    print("\n📋 Создание тестовых правил...")
    
    # Очищаем существующие правила
    Rule.objects.all().delete()
    
    rules_data = [
        {
            "name": "Высокая сумма транзакции",
            "rule_type": "amount_threshold",
            "description": "Транзакции свыше 5000 рублей",
            "condition": {"field": "amount", "operator": ">", "value": 5000},
            "is_active": True,
            "priority": 1
        },
        {
            "name": "Подозрительные аккаунты",
            "rule_type": "account_blacklist",
            "description": "Транзакции с подозрительных аккаунтов",
            "condition": {"field": "from_account", "operator": "in", "value": ["suspicious_user", "fraud_user"]},
            "is_active": True,
            "priority": 2
        },
        {
            "name": "Нерабочее время",
            "rule_type": "time_based",
            "description": "Транзакции в нерабочее время (22:00-06:00)",
            "condition": {"field": "hour", "operator": "not_between", "value": [6, 22]},
            "is_active": True,
            "priority": 3
        },
        {
            "name": "Международные переводы",
            "rule_type": "location_based",
            "description": "Переводы в другие страны",
            "condition": {"field": "country", "operator": "!=", "value": "RU"},
            "is_active": False,  # Неактивное правило для тестирования
            "priority": 4
        }
    ]
    
    rules = []
    for rule_data in rules_data:
        rule = Rule.objects.create(**rule_data)
        rules.append(rule)
        print(f"✅ Создано правило: {rule.name}")
    
    return rules

def generate_http_requests():
    """Генерация HTTP запросов для метрик"""
    print("\n🌐 Генерация HTTP запросов...")
    
    import requests
    
    # Список эндпоинтов для тестирования
    endpoints = [
        "http://localhost:8000/metrics",
        "http://localhost:8000/admin/",
        "http://localhost:8000/api/transactions"
    ]
    
    # Генерируем запросы
    for i in range(50):
        try:
            endpoint = random.choice(endpoints)
            response = requests.get(endpoint, timeout=5)
            print(f"📡 Запрос {i+1}/50: {endpoint} -> {response.status_code}")
        except Exception as e:
            print(f"❌ Ошибка запроса {i+1}: {e}")
        
        # Небольшая задержка между запросами
        import time
        time.sleep(0.1)
    
    print("✅ HTTP запросы сгенерированы")

def main():
    """Основная функция"""
    print("🚀 Генерация тестовых данных для мониторинга")
    print("=" * 60)
    
    try:
        # Создаем тестовые транзакции
        transactions = create_test_transactions()
        
        # Создаем тестовые правила
        rules = create_test_rules()
        
        # Генерируем HTTP запросы
        generate_http_requests()
        
        print("\n" + "=" * 60)
        print("🎉 Тестовые данные созданы!")
        print("\n📊 Теперь в системе есть данные для мониторинга:")
        print("• Транзакции с различными статусами")
        print("• Правила обнаружения мошенничества")
        print("• HTTP метрики")
        print("\n🔍 Проверьте:")
        print("• Prometheus: http://localhost:9090")
        print("• Grafana: http://localhost:3000")
        print("• Django Admin: http://localhost:8000/admin/")
        
    except Exception as e:
        print(f"❌ Ошибка при создании тестовых данных: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()


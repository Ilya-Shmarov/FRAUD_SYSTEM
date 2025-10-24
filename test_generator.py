#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы исправленного генератора
"""
import os
import sys
import django

# Настройка Django
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')

try:
    django.setup()
    from app.transactions.models import Transaction
    from app.rules.engine import RuleEngine
    from app.rules.models import Rule
    print("✅ Django подключен")
except Exception as e:
    print(f"❌ Ошибка Django: {e}")
    sys.exit(1)

def test_rules():
    """Тестирование правил"""
    print("🔍 ТЕСТИРОВАНИЕ ПРАВИЛ")
    print("=" * 40)
    
    # Проверяем правила
    rules = Rule.objects.filter(is_active=True)
    print(f"📋 Активных правил в БД: {rules.count()}")
    
    for rule in rules:
        print(f"   - {rule.name} ({rule.rule_type})")
    
    # Тестируем RuleEngine
    try:
        rule_engine = RuleEngine()
        print(f"✅ RuleEngine загружен: {len(rule_engine.rules_cache)} правил")
        
        # Создаем тестовую транзакцию
        from datetime import datetime
        import decimal
        import uuid
        from django.utils import timezone
        
        test_transaction = Transaction.objects.create(
            correlation_id=str(uuid.uuid4()),
            amount=decimal.Decimal('150000.00'),  # Большая сумма для срабатывания правил
            from_account='TEST_USER_123',
            to_account='TEST_MERCHANT_456',
            transaction_type='transfer',
            timestamp=timezone.now(),
            status='pending',
            is_fraud=False,
            fraud_score=0.0,
            metadata={'source': 'test'}
        )
        
        print(f"📝 Создана тестовая транзакция: {test_transaction.correlation_id}")
        print(f"   Сумма: ${test_transaction.amount}")
        
        # Проверяем правилами
        is_fraud, triggered_rules, fraud_score = rule_engine.evaluate_transaction(test_transaction)
        
        print(f"✅ Результат проверки:")
        print(f"   Мошенничество: {'ДА' if is_fraud else 'НЕТ'}")
        print(f"   Fraud Score: {fraud_score:.2f}")
        
        if triggered_rules:
            print(f"   🚨 Сработавшие правила:")
            for rule in triggered_rules:
                print(f"      - {rule['rule_name']}")
        
        # Обновляем транзакцию
        test_transaction.is_fraud = is_fraud
        test_transaction.fraud_score = fraud_score
        test_transaction.status = 'fraud' if is_fraud else 'processed'
        test_transaction.save()
        
        print(f"✅ Тестовая транзакция обновлена")
        
        # Удаляем тестовую транзакцию
        test_transaction.delete()
        print(f"🗑️  Тестовая транзакция удалена")
        
    except Exception as e:
        print(f"❌ Ошибка тестирования: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_rules()

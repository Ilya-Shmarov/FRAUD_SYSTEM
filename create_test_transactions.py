#!/usr/bin/env python
import os
import sys
import django
from datetime import datetime, timezone

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction, Rule, RuleExecutionLog

def create_test_transactions():
    """Создание тестовых транзакций для демонстрации"""
    print("=== Создание тестовых транзакций ===")
    
    # Очищаем существующие транзакции
    Transaction.objects.all().delete()
    RuleExecutionLog.objects.all().delete()
    
    # Создаем тестовые транзакции
    transactions = [
        {
            'amount': 1000.00,
            'from_account': 'ACC001234567890',
            'to_account': 'ACC002345678901',
            'transaction_type': 'transfer',
            'timestamp': datetime.now(timezone.utc),
            'status': 'processed',
            'is_fraud': False,
            'fraud_score': 0.1
        },
        {
            'amount': 150000.00,  # Подозрительная транзакция
            'from_account': 'ACC001234567890',
            'to_account': 'ACC002345678901',
            'transaction_type': 'transfer',
            'timestamp': datetime.now(timezone.utc),
            'status': 'fraud',
            'is_fraud': True,
            'fraud_score': 0.95
        },
        {
            'amount': 500.00,
            'from_account': 'ACC001234567890',
            'to_account': 'ACC003456789012',
            'transaction_type': 'transfer',
            'timestamp': datetime.now(timezone.utc),
            'status': 'processed',
            'is_fraud': False,
            'fraud_score': 0.2
        },
        {
            'amount': 750.00,
            'from_account': 'ACC001234567890',
            'to_account': 'ACC004567890123',
            'transaction_type': 'transfer',
            'timestamp': datetime.now(timezone.utc),
            'status': 'processed',
            'is_fraud': False,
            'fraud_score': 0.15
        },
        {
            'amount': 200000.00,  # Еще одна подозрительная транзакция
            'from_account': 'ACC005678901234',
            'to_account': 'ACC006789012345',
            'transaction_type': 'transfer',
            'timestamp': datetime.now(timezone.utc),
            'status': 'fraud',
            'is_fraud': True,
            'fraud_score': 0.98
        }
    ]
    
    created_transactions = []
    for i, tx_data in enumerate(transactions, 1):
        transaction = Transaction.objects.create(**tx_data)
        created_transactions.append(transaction)
        print(f"Создана транзакция {i}: {transaction.amount} от {transaction.from_account} к {transaction.to_account}")
    
    # Создаем логи выполнения правил
    print("\n=== Создание логов выполнения правил ===")
    rules = Rule.objects.all()
    
    for transaction in created_transactions:
        for rule in rules:
            # Определяем, сработало ли правило
            triggered = False
            details = {}
            
            if rule.rule_type == 'threshold' and transaction.amount > 100000:
                triggered = True
                details = {'threshold_exceeded': True, 'amount': float(transaction.amount)}
            elif rule.rule_type == 'pattern' and transaction.amount < 1000:
                triggered = True
                details = {'small_transaction': True, 'amount': float(transaction.amount)}
            elif rule.rule_type == 'ml' and transaction.fraud_score > 0.7:
                triggered = True
                details = {'ml_score': transaction.fraud_score}
            
            RuleExecutionLog.objects.create(
                transaction=transaction,
                rule=rule,
                triggered=triggered,
                details=details
            )
            
            if triggered:
                print(f"Правило '{rule.name}' сработало для транзакции {transaction.id}")
    
    print(f"\n=== Итого создано ===")
    print(f"Транзакций: {Transaction.objects.count()}")
    print(f"Логов правил: {RuleExecutionLog.objects.count()}")
    print(f"Подозрительных транзакций: {Transaction.objects.filter(is_fraud=True).count()}")
    
    return created_transactions

if __name__ == "__main__":
    create_test_transactions()


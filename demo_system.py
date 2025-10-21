#!/usr/bin/env python
import os
import sys
import django
from datetime import datetime, timezone

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction, Rule, RuleExecutionLog

def demo_system():
    """Демонстрация работы системы обнаружения мошенничества"""
    print("=" * 60)
    print("🔍 ДЕМОНСТРАЦИЯ СИСТЕМЫ ОБНАРУЖЕНИЯ МОШЕННИЧЕСТВА")
    print("=" * 60)
    
    # 1. Показываем активные правила
    print("\n📋 АКТИВНЫЕ ПРАВИЛА ОБНАРУЖЕНИЯ МОШЕННИЧЕСТВА:")
    print("-" * 50)
    rules = Rule.objects.filter(is_active=True).order_by('priority')
    for rule in rules:
        print(f"• {rule.name} ({rule.rule_type})")
        print(f"  Описание: {rule.description}")
        print(f"  Приоритет: {rule.priority}")
        print()
    
    # 2. Показываем все транзакции
    print("💳 ВСЕ ТРАНЗАКЦИИ В СИСТЕМЕ:")
    print("-" * 50)
    transactions = Transaction.objects.all().order_by('-timestamp')
    for tx in transactions:
        status_emoji = "🚨" if tx.is_fraud else "✅"
        print(f"{status_emoji} ID: {str(tx.id)[:8]}...")
        print(f"   Сумма: {tx.amount:,.2f} руб.")
        print(f"   От: {tx.from_account} → К: {tx.to_account}")
        print(f"   Статус: {tx.status} | Мошенничество: {'Да' if tx.is_fraud else 'Нет'}")
        print(f"   Оценка риска: {tx.fraud_score:.2f}")
        print(f"   Время: {tx.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        print()
    
    # 3. Анализ мошеннических транзакций
    print("🚨 АНАЛИЗ МОШЕННИЧЕСКИХ ТРАНЗАКЦИЙ:")
    print("-" * 50)
    fraud_transactions = Transaction.objects.filter(is_fraud=True)
    total_fraud_amount = sum(tx.amount for tx in fraud_transactions)
    
    print(f"Количество подозрительных транзакций: {fraud_transactions.count()}")
    print(f"Общая сумма подозрительных транзакций: {total_fraud_amount:,.2f} руб.")
    print()
    
    for tx in fraud_transactions:
        print(f"🔴 Транзакция {str(tx.id)[:8]}... - {tx.amount:,.2f} руб.")
        print(f"   Оценка риска: {tx.fraud_score:.2f}")
        
        # Показываем, какие правила сработали
        triggered_rules = RuleExecutionLog.objects.filter(
            transaction=tx, 
            triggered=True
        ).select_related('rule')
        
        if triggered_rules:
            print("   Сработавшие правила:")
            for log in triggered_rules:
                print(f"     • {log.rule.name}: {log.details}")
        print()
    
    # 4. Статистика по правилам
    print("📊 СТАТИСТИКА СРАБАТЫВАНИЯ ПРАВИЛ:")
    print("-" * 50)
    for rule in rules:
        triggered_count = RuleExecutionLog.objects.filter(
            rule=rule, 
            triggered=True
        ).count()
        total_count = RuleExecutionLog.objects.filter(rule=rule).count()
        
        if total_count > 0:
            percentage = (triggered_count / total_count) * 100
            print(f"• {rule.name}: {triggered_count}/{total_count} ({percentage:.1f}%)")
        else:
            print(f"• {rule.name}: 0/0 (0%)")
    
    # 5. Рекомендации
    print("\n💡 РЕКОМЕНДАЦИИ:")
    print("-" * 50)
    if fraud_transactions.exists():
        print("• Обнаружены подозрительные транзакции - требуется ручная проверка")
        print("• Рекомендуется заблокировать аккаунты с высоким риском")
        print("• Необходимо уведомить службу безопасности")
    else:
        print("• Подозрительных транзакций не обнаружено")
        print("• Система работает в штатном режиме")
    
    print("\n" + "=" * 60)
    print("🎯 ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
    print("=" * 60)
    
    # 6. Инструкции по доступу к админ-панели
    print("\n🔧 ДОСТУП К АДМИН-ПАНЕЛИ:")
    print("-" * 50)
    print("URL: http://localhost:8000/admin")
    print("Логин: admin")
    print("Пароль: admin")
    print("\nВ админ-панели вы можете:")
    print("• Просматривать все транзакции")
    print("• Анализировать логи выполнения правил")
    print("• Управлять правилами обнаружения мошенничества")
    print("• Экспортировать данные в CSV")

if __name__ == "__main__":
    demo_system()


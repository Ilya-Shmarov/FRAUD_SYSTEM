#!/usr/bin/env python
import os
import sys
import django
from datetime import datetime, timezone

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction, Rule, RuleExecutionLog

def show_transactions_guide():
    """Руководство по просмотру транзакций и результатов обнаружения мошенничества"""
    
    print("=" * 80)
    print("📊 РУКОВОДСТВО ПО ПРОСМОТРУ ТРАНЗАКЦИЙ И ОБНАРУЖЕНИЮ МОШЕННИЧЕСТВА")
    print("=" * 80)
    
    print("\n🔍 СПОСОБ 1: DJANGO ADMIN PANEL (РЕКОМЕНДУЕТСЯ)")
    print("-" * 60)
    print("1. Откройте браузер и перейдите по адресу: http://localhost:8000/admin")
    print("2. Войдите в систему:")
    print("   Логин: admin")
    print("   Пароль: admin")
    print("3. В админ-панели вы увидите разделы:")
    print("   • TRANSACTIONS → Transactions - все транзакции")
    print("   • TRANSACTIONS → Rules - правила обнаружения мошенничества")
    print("   • TRANSACTIONS → Rule execution logs - логи выполнения правил")
    print("   • TRANSACTIONS → Notifications - уведомления")
    
    print("\n📋 СПОСОБ 2: КОМАНДНАЯ СТРОКА")
    print("-" * 60)
    print("Выполните команду: docker compose exec web python check_db.py")
    print("Эта команда покажет:")
    print("• Общее количество транзакций")
    print("• Количество мошеннических транзакций")
    print("• Последние транзакции")
    print("• Активные правила")
    
    print("\n📈 СПОСОБ 3: PROMETHEUS И GRAFANA")
    print("-" * 60)
    print("1. Prometheus: http://localhost:9090")
    print("   - Перейдите в Status → Targets")
    print("   - Убедитесь, что django target UP")
    print("   - В Graph введите: fraud_detection_transactions_total")
    print("2. Grafana: http://localhost:3000 (admin/admin)")
    print("   - Создайте дашборд с метриками транзакций")
    print("   - Используйте запросы: fraud_detection_*")
    
    print("\n🔧 СПОСОБ 4: ПРОГРАММНЫЙ ДОСТУП")
    print("-" * 60)
    print("Используйте скрипт: docker compose exec web python demo_system.py")
    print("Этот скрипт покажет подробный анализ всех транзакций")
    
    # Показываем текущие данные
    print("\n" + "=" * 80)
    print("📊 ТЕКУЩИЕ ДАННЫЕ В СИСТЕМЕ")
    print("=" * 80)
    
    # Общая статистика
    total_transactions = Transaction.objects.count()
    fraud_transactions = Transaction.objects.filter(is_fraud=True).count()
    processed_transactions = Transaction.objects.filter(status='processed').count()
    blocked_transactions = Transaction.objects.filter(status='fraud').count()
    
    print(f"\n📈 ОБЩАЯ СТАТИСТИКА:")
    print(f"• Всего транзакций: {total_transactions}")
    print(f"• Мошеннических: {fraud_transactions}")
    print(f"• Обработанных: {processed_transactions}")
    print(f"• Заблокированных: {blocked_transactions}")
    
    # Детальный анализ транзакций
    print(f"\n💳 ДЕТАЛЬНЫЙ АНАЛИЗ ТРАНЗАКЦИЙ:")
    print("-" * 60)
    
    transactions = Transaction.objects.all().order_by('-timestamp')
    for i, tx in enumerate(transactions, 1):
        status_emoji = "🚨" if tx.is_fraud else "✅"
        print(f"{status_emoji} Транзакция #{i}")
        print(f"   ID: {str(tx.id)[:8]}...")
        print(f"   Сумма: {tx.amount:,.2f} руб.")
        print(f"   От: {tx.from_account}")
        print(f"   К: {tx.to_account}")
        print(f"   Статус: {tx.status}")
        print(f"   Мошенничество: {'ДА' if tx.is_fraud else 'НЕТ'}")
        print(f"   Оценка риска: {tx.fraud_score:.2f}")
        print(f"   Время: {tx.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Показываем сработавшие правила
        triggered_rules = RuleExecutionLog.objects.filter(
            transaction=tx, 
            triggered=True
        ).select_related('rule')
        
        if triggered_rules:
            print(f"   🔴 Сработавшие правила:")
            for log in triggered_rules:
                print(f"      • {log.rule.name}")
        print()
    
    # Анализ по правилам
    print(f"\n🔍 АНАЛИЗ ПО ПРАВИЛАМ:")
    print("-" * 60)
    
    rules = Rule.objects.filter(is_active=True)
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
    
    print("\n" + "=" * 80)
    print("🎯 РЕКОМЕНДАЦИИ ПО ИСПОЛЬЗОВАНИЮ")
    print("=" * 80)
    
    print("\n1. 📱 ДЛЯ БЫСТРОГО ПРОСМОТРА:")
    print("   Используйте Django Admin: http://localhost:8000/admin")
    
    print("\n2. 📊 ДЛЯ АНАЛИЗА И МОНИТОРИНГА:")
    print("   Используйте Prometheus: http://localhost:9090")
    print("   Используйте Grafana: http://localhost:3000")
    
    print("\n3. 🔧 ДЛЯ ПРОГРАММНОГО ДОСТУПА:")
    print("   docker compose exec web python demo_system.py")
    print("   docker compose exec web python check_db.py")
    
    print("\n4. 🚨 ДЛЯ МОНИТОРИНГА МОШЕННИЧЕСТВА:")
    print("   Обратите внимание на транзакции с is_fraud=True")
    print("   Проверьте логи выполнения правил")
    print("   Анализируйте оценки риска (fraud_score > 0.7)")

if __name__ == "__main__":
    show_transactions_guide()





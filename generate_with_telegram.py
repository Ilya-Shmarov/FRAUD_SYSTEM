#!/usr/bin/env python3
"""
Генератор транзакций с проверкой правилами и Telegram уведомлениями
Создает транзакции, проверяет их правилами и отправляет уведомления при обнаружении мошенничества
"""
import os
import sys
import django
from pathlib import Path
import uuid
from datetime import datetime, timedelta
import random
import decimal
from django.utils import timezone

# Настройка Django
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')

try:
    django.setup()
    from app.transactions.models import Transaction
    from app.notifications.notification_sender import UniversalNotificationSender
    from app.rules.engine import RuleEngine
    print("✅ Django подключен")
except Exception as e:
    print(f"❌ Ошибка Django: {e}")
    sys.exit(1)

def create_transaction_with_notifications():
    """Создает транзакцию и проверяет её правилами для определения мошенничества"""
    try:
        # Создаем транзакцию БЕЗ предварительного определения мошенничества
        # Генерируем случайные данные, которые могут сработать на правилах
        
        # Случайно выбираем тип транзакции
        transaction_type = random.choice(['transfer', 'payment', 'withdrawal'])
        
        # Генерируем сумму - иногда большие суммы для срабатывания правил
        if random.random() < 0.3:  # 30% шанс на большую сумму
            amount = random.uniform(100000, 500000)  # Большие суммы для срабатывания правил
            from_account = f"SUSPICIOUS_{random.randint(1, 999)}"
        else:
            amount = random.uniform(100, 50000)  # Обычные суммы
            from_account = f"USER_{random.randint(1, 999)}"
        
        to_account = f"MERCHANT_{random.randint(100000, 999999)}"
        
        # Случайно выбираем время - иногда ночное время для срабатывания правил
        if random.random() < 0.2:  # 20% шанс на ночное время
            hour = random.choice([23, 0, 1, 2, 3, 4, 5, 6])  # Ночное время
            timestamp = timezone.now().replace(hour=hour, minute=random.randint(0, 59))
        else:
            timestamp = timezone.now() - timedelta(days=random.randint(0, 30))
        
        # Создаем транзакцию с начальными значениями
        transaction = Transaction.objects.create(
            correlation_id=str(uuid.uuid4()),
            amount=decimal.Decimal(str(round(amount, 2))),
            from_account=from_account,
            to_account=to_account,
            transaction_type=transaction_type,
            timestamp=timestamp,
            status='pending',  # Начальный статус
            is_fraud=False,   # По умолчанию НЕ мошенничество
            fraud_score=0.0,  # Начальный score
            metadata={'source': 'telegram_generator'}
        )
        
        print(f"📝 Создана транзакция: {transaction.correlation_id}")
        print(f"   Сумма: ${transaction.amount}")
        print(f"   От: {transaction.from_account}")
        print(f"   Время: {transaction.timestamp.strftime('%H:%M')}")
        
        # Теперь проверяем правилами
        print("🔍 Проверка правилами...")
        rule_engine = RuleEngine()
        
        is_fraud, triggered_rules, fraud_score = rule_engine.evaluate_transaction(transaction)
        
        # Обновляем транзакцию на основе результатов правил
        transaction.is_fraud = is_fraud
        transaction.fraud_score = fraud_score
        transaction.status = 'fraud' if is_fraud else 'processed'
        transaction.metadata['triggered_rules'] = triggered_rules
        transaction.save()
        
        print(f"✅ Результат проверки правилами:")
        print(f"   Мошенничество: {'ДА' if is_fraud else 'НЕТ'}")
        print(f"   Fraud Score: {fraud_score:.2f}")
        
        if triggered_rules:
            print(f"   🚨 Сработавшие правила:")
            for rule in triggered_rules:
                print(f"      - {rule['rule_name']}")
        
        # Отправляем уведомления только если правила сработали
        if is_fraud:
            print(f"🚨 Мошенническая транзакция обнаружена правилами!")
            
            # Отправляем уведомления
            try:
                sender = UniversalNotificationSender()
                notifications_sent = sender.send_fraud_notification(transaction)
                print(f"   📱 Уведомления отправлены через: {', '.join(notifications_sent)}")
                
                # Проверяем записи уведомлений
                from app.notifications.models import Notification
                notifications = Notification.objects.filter(transaction=transaction)
                print(f"   📊 Создано записей уведомлений: {notifications.count()}")
                
            except Exception as e:
                print(f"   ❌ Ошибка отправки уведомлений: {e}")
        else:
            print(f"✅ Транзакция прошла проверку - мошенничество не обнаружено")
        
        return transaction, None
        
    except Exception as e:
        return None, str(e)

def test_telegram_directly():
    """Прямой тест Telegram API"""
    print("\n📱 ПРЯМОЙ ТЕСТ TELEGRAM API")
    print("=" * 40)
    
    try:
        import requests
        from django.conf import settings
        
        bot_token = settings.TELEGRAM_BOT_TOKEN
        chat_id = settings.TELEGRAM_CHAT_ID
        
        print(f"Bot Token: {bot_token[:10]}...")
        print(f"Chat ID: {chat_id}")
        
        if not bot_token or not chat_id:
            print("❌ Telegram настройки не найдены!")
            return False
        
        # Тестовое сообщение
        message = """
🧪 ТЕСТ TELEGRAM УВЕДОМЛЕНИЙ

Это тестовое сообщение для проверки работы Telegram бота.

✅ Если вы видите это сообщение - Telegram работает!
        """
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            'chat_id': chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        print("Отправка тестового сообщения...")
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            print("✅ Тестовое сообщение отправлено успешно!")
            return True
        else:
            print(f"❌ Ошибка отправки: {response.status_code}")
            print(f"Ответ: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка тестирования Telegram: {e}")
        return False

def main():
    """Главная функция"""
    print("🎲 ГЕНЕРАТОР ТРАНЗАКЦИЙ С ПРОВЕРКОЙ ПРАВИЛАМИ")
    print("=" * 60)
    
    # Проверяем, что правила загружены
    try:
        rule_engine = RuleEngine()
        rules_count = len(rule_engine.rules_cache)
        print(f"📋 Загружено активных правил: {rules_count}")
        
        if rules_count == 0:
            print("⚠️  ВНИМАНИЕ: Нет активных правил! Запустите init_rules.py")
            print("   python init_rules.py")
            return
            
    except Exception as e:
        print(f"❌ Ошибка загрузки правил: {e}")
        return
    
    # Сначала тестируем Telegram
    telegram_works = test_telegram_directly()
    
    if not telegram_works:
        print("\n❌ Telegram не работает! Проверьте настройки.")
        print("Настройки в docker-compose.yml:")
        print("- TELEGRAM_BOT_TOKEN")
        print("- TELEGRAM_CHAT_ID")
        return
    
    print("\n🚀 Создание транзакций с проверкой правилами...")
    print("   (Транзакции будут проверяться правилами для определения мошенничества)")
    
    created = 0
    errors = 0
    fraud_count = 0
    triggered_rules_stats = {}
    
    for i in range(20):  # Создаем 20 транзакций
        try:
            print(f"\n--- Транзакция {i + 1}/20 ---")
            transaction, error = create_transaction_with_notifications()
            
            if transaction:
                created += 1
                if transaction.is_fraud:
                    fraud_count += 1
                    
                    # Собираем статистику по сработавшим правилам
                    if 'triggered_rules' in transaction.metadata:
                        for rule in transaction.metadata['triggered_rules']:
                            rule_name = rule['rule_name']
                            triggered_rules_stats[rule_name] = triggered_rules_stats.get(rule_name, 0) + 1
            else:
                errors += 1
                print(f"❌ Ошибка {i + 1}: {error}")
                
        except Exception as e:
            errors += 1
            print(f"❌ Критическая ошибка {i + 1}: {e}")
    
    print(f"\n📊 РЕЗУЛЬТАТ:")
    print(f"   ✅ Создано: {created}")
    print(f"   🚨 Мошеннических (обнаружено правилами): {fraud_count}")
    print(f"   ❌ Ошибок: {errors}")
    print(f"   📈 Процент мошенничества: {(fraud_count/created*100):.1f}%" if created > 0 else "   📈 Процент мошенничества: 0%")
    
    # Статистика по правилам
    if triggered_rules_stats:
        print(f"\n🚨 СТАТИСТИКА ПО ПРАВИЛАМ:")
        for rule_name, count in triggered_rules_stats.items():
            print(f"   - {rule_name}: {count} раз")
    
    # Общая статистика
    try:
        total = Transaction.objects.count()
        fraud_total = Transaction.objects.filter(is_fraud=True).count()
        print(f"\n📈 ОБЩАЯ СТАТИСТИКА БД:")
        print(f"   Всего транзакций: {total}")
        print(f"   Всего мошеннических: {fraud_total}")
        print(f"   Общий процент мошенничества: {(fraud_total/total*100):.1f}%" if total > 0 else "   Общий процент мошенничества: 0%")
    except:
        pass
    
    print(f"\n🌐 Откройте Django Admin: http://localhost:8000/admin/")
    print(f"📊 Или экспорт: http://localhost:8000/export/")
    print(f"📱 Проверьте Telegram канал на наличие уведомлений!")
    print(f"\n✅ Генератор теперь использует RuleEngine для проверки транзакций!")

if __name__ == "__main__":
    main()


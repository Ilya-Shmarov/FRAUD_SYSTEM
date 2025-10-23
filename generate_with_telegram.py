#!/usr/bin/env python3
"""
Исправленный генератор транзакций с Telegram уведомлениями
Создает транзакции И отправляет уведомления в Telegram
"""
import os
import sys
import django
from pathlib import Path
import uuid
from datetime import datetime, timedelta
import random
import decimal

# Настройка Django
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')

try:
    django.setup()
    from app.transactions.models import Transaction
    from app.notifications.notification_sender import UniversalNotificationSender
    print("✅ Django подключен")
except Exception as e:
    print(f"❌ Ошибка Django: {e}")
    sys.exit(1)

def create_transaction_with_notifications():
    """Создает транзакцию и отправляет уведомления если это мошенничество"""
    try:
        # Простые данные
        is_fraud = random.choice([True, False, False, False, False])  # 20% мошеннических
        
        if is_fraud:
            amount = random.uniform(100000, 300000)
            from_account = f"SUSPICIOUS_{random.randint(1, 999)}"
            fraud_score = random.uniform(0.8, 0.95)
            status = 'fraud'
        else:
            amount = random.uniform(100, 50000)
            from_account = f"USER_{random.randint(1, 999)}"
            fraud_score = random.uniform(0.0, 0.3)
            status = 'processed'
        
        to_account = f"MERCHANT_{random.randint(100000, 999999)}"
        
        # Создаем транзакцию
        transaction = Transaction.objects.create(
            correlation_id=str(uuid.uuid4()),
            amount=decimal.Decimal(str(round(amount, 2))),
            from_account=from_account,
            to_account=to_account,
            transaction_type=random.choice(['transfer', 'payment', 'withdrawal']),
            timestamp=datetime.now() - timedelta(days=random.randint(0, 30)),
            status=status,
            is_fraud=is_fraud,
            fraud_score=fraud_score,
            metadata={'source': 'telegram_generator'}
        )
        
        # Если это мошенническая транзакция - отправляем уведомления
        if is_fraud:
            print(f"🚨 Мошенническая транзакция создана: {transaction.correlation_id}")
            print(f"   Сумма: ${transaction.amount}")
            print(f"   От: {transaction.from_account}")
            print(f"   Fraud Score: {transaction.fraud_score}")
            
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
    print("🎲 ГЕНЕРАТОР ТРАНЗАКЦИЙ С TELEGRAM УВЕДОМЛЕНИЯМИ")
    print("=" * 60)
    
    # Сначала тестируем Telegram
    telegram_works = test_telegram_directly()
    
    if not telegram_works:
        print("\n❌ Telegram не работает! Проверьте настройки.")
        print("Настройки в docker-compose.yml:")
        print("- TELEGRAM_BOT_TOKEN")
        print("- TELEGRAM_CHAT_ID")
        return
    
    print("\n🚀 Создание транзакций с уведомлениями...")
    
    created = 0
    errors = 0
    fraud_count = 0
    
    for i in range(20):  # Создаем 20 транзакций
        try:
            transaction, error = create_transaction_with_notifications()
            
            if transaction:
                created += 1
                if transaction.is_fraud:
                    fraud_count += 1
                
                if (i + 1) % 5 == 0:
                    print(f"✅ Создано {i + 1} транзакций...")
            else:
                errors += 1
                print(f"❌ Ошибка {i + 1}: {error}")
                
        except Exception as e:
            errors += 1
            print(f"❌ Критическая ошибка {i + 1}: {e}")
    
    print(f"\n📊 РЕЗУЛЬТАТ:")
    print(f"   ✅ Создано: {created}")
    print(f"   🚨 Мошеннических: {fraud_count}")
    print(f"   ❌ Ошибок: {errors}")
    
    # Статистика
    try:
        total = Transaction.objects.count()
        fraud_total = Transaction.objects.filter(is_fraud=True).count()
        print(f"   📈 Всего в БД: {total}")
        print(f"   🚨 Всего мошеннических: {fraud_total}")
    except:
        pass
    
    print(f"\n🌐 Откройте Django Admin: http://localhost:8000/admin/")
    print(f"📊 Или экспорт: http://localhost:8000/export/")
    print(f"📱 Проверьте Telegram канал на наличие уведомлений!")

if __name__ == "__main__":
    main()

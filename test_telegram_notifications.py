#!/usr/bin/env python3
"""
Тест уведомлений в Telegram канале
"""
import os
import sys
import django
from pathlib import Path

# Добавляем путь к проекту
sys.path.append(str(Path(__file__).parent))

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction
from app.notifications.sender import NotificationSender
from datetime import datetime

def test_telegram_notification():
    """Тестирование отправки уведомления в Telegram"""
    print("🔍 Тестирование уведомлений в Telegram...")
    
    # Создаем тестовую транзакцию
    test_transaction = Transaction(
        correlation_id="test-123",
        amount=1000.50,
        from_account="test-from-account",
        to_account="test-to-account",
        timestamp=datetime.now(),
        is_fraud=True,
        fraud_score=0.95,
        status="fraud"
    )
    
    # Тестовые правила
    triggered_rules = [
        {
            "rule_name": "Высокая сумма транзакции",
            "description": "Сумма превышает 1000 рублей",
            "score": 0.7
        },
        {
            "rule_name": "Подозрительное время",
            "description": "Транзакция в нерабочее время",
            "score": 0.8
        }
    ]
    
    # Отправляем уведомление
    sender = NotificationSender()
    
    print(f"📱 Отправка уведомления для транзакции {test_transaction.correlation_id}")
    print(f"💰 Сумма: {test_transaction.amount}")
    print(f"🎯 Fraud Score: {test_transaction.fraud_score}")
    print(f"📋 Сработавших правил: {len(triggered_rules)}")
    
    try:
        sender.send_fraud_alert(test_transaction, triggered_rules)
        print("✅ Уведомление отправлено успешно!")
        return True
    except Exception as e:
        print(f"❌ Ошибка при отправке уведомления: {e}")
        return False

def test_telegram_connection():
    """Тестирование подключения к Telegram API"""
    print("🔗 Проверка подключения к Telegram API...")
    
    import requests
    
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN', '')
    chat_id = os.getenv('TELEGRAM_CHAT_ID', '')
    
    if not bot_token or not chat_id:
        print("❌ Не настроены переменные TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID")
        return False
    
    try:
        # Проверяем информацию о боте
        url = f"https://api.telegram.org/bot{bot_token}/getMe"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        bot_info = response.json()
        if bot_info.get('ok'):
            print(f"✅ Бот подключен: @{bot_info['result']['username']}")
        else:
            print("❌ Ошибка получения информации о боте")
            return False
            
        # Проверяем доступ к чату
        url = f"https://api.telegram.org/bot{bot_token}/getChat"
        params = {'chat_id': chat_id}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        chat_info = response.json()
        if chat_info.get('ok'):
            print(f"✅ Чат доступен: {chat_info['result'].get('title', 'Unknown')}")
        else:
            print("❌ Ошибка доступа к чату")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ Ошибка подключения к Telegram: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Запуск тестирования уведомлений Telegram")
    print("=" * 50)
    
    # Проверяем подключение
    if test_telegram_connection():
        print("\n" + "=" * 50)
        # Тестируем отправку уведомления
        test_telegram_notification()
    else:
        print("\n❌ Не удалось подключиться к Telegram. Проверьте настройки.")
    
    print("\n" + "=" * 50)
    print("🏁 Тестирование завершено")


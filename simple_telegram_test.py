#!/usr/bin/env python3
"""
Простой тест уведомлений в Telegram канале
"""
import os
import requests

def test_telegram_connection():
    """Тестирование подключения к Telegram API"""
    print("🔗 Проверка подключения к Telegram API...")
    
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN', '8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk')
    chat_id = os.getenv('TELEGRAM_CHAT_ID', '-1002959475162')
    
    if not bot_token or not chat_id:
        print("❌ Не настроены переменные TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID")
        return False
    
    try:
        # Проверяем информацию о боте
        print(f"🤖 Проверка бота с токеном: {bot_token[:10]}...")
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
        print(f"💬 Проверка чата: {chat_id}")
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

def test_send_message():
    """Тестирование отправки сообщения"""
    print("\n📱 Тестирование отправки сообщения...")
    
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN', '8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk')
    chat_id = os.getenv('TELEGRAM_CHAT_ID', '-1002959475162')
    
    test_message = """
🚨 ТЕСТ СИСТЕМЫ ОБНАРУЖЕНИЯ МОШЕННИЧЕСТВА

💳 Транзакция: test-123
💰 Сумма: 1000.50 
👤 От: test-from-account
👥 Кому: test-to-account
🕐 Время: 2024-01-01 12:00:00

📋 Сработавшие правила:
• Высокая сумма транзакции
• Подозрительное время

✅ Система уведомлений работает корректно!
    """
    
    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            'chat_id': chat_id,
            'text': test_message,
            'parse_mode': 'HTML'
        }
        
        print("📤 Отправка тестового сообщения...")
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        
        result = response.json()
        if result.get('ok'):
            print("✅ Тестовое сообщение отправлено успешно!")
            print(f"📨 ID сообщения: {result['result']['message_id']}")
            return True
        else:
            print(f"❌ Ошибка отправки: {result}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка при отправке сообщения: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Тестирование уведомлений Telegram")
    print("=" * 50)
    
    # Проверяем подключение
    if test_telegram_connection():
        print("\n" + "=" * 50)
        # Тестируем отправку сообщения
        test_send_message()
    else:
        print("\n❌ Не удалось подключиться к Telegram. Проверьте настройки.")
    
    print("\n" + "=" * 50)
    print("🏁 Тестирование завершено")


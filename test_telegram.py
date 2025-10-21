import requests
import json

# Настройки Telegram
BOT_TOKEN = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
CHAT_ID = "-1002959475162"

def test_telegram():
    print("Testing Telegram notifications...")
    
    # Тестовое сообщение
    message = """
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
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {
            'chat_id': CHAT_ID,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        print("Sending test message...")
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('ok'):
                print("✅ Test message sent successfully!")
                print(f"Message ID: {result['result']['message_id']}")
            else:
                print(f"❌ Error: {result}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_telegram()


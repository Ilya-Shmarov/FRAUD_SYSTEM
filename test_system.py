#!/usr/bin/env python3
"""
Тестирование системы мониторинга с транзакциями
"""
import requests
import json
import time
import random
from datetime import datetime

def test_django_metrics():
    """Тестирование метрик Django"""
    print("📊 Тестирование метрик Django...")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            print("✅ Django метрики работают")
            
            metrics = response.text
            key_metrics = [
                "fraud_detection_transactions_total",
                "fraud_detection_fraud_transactions_total",
                "http_requests_total"
            ]
            
            for metric in key_metrics:
                if metric in metrics:
                    print(f"✅ Найдена метрика: {metric}")
                else:
                    print(f"⚠️  Метрика не найдена: {metric}")
            
            return True
        else:
            print(f"❌ Django метрики: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Django метрики: {e}")
        return False

def test_prometheus():
    """Тестирование Prometheus"""
    print("\n🔍 Тестирование Prometheus...")
    
    try:
        # Проверяем targets
        response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
        if response.status_code == 200:
            data = response.json()
            targets = data.get('data', {}).get('activeTargets', [])
            
            django_target = None
            for target in targets:
                job = target.get('labels', {}).get('job', '')
                if job == 'django':
                    django_target = target
                    break
            
            if django_target:
                health = django_target.get('health', 'unknown')
                if health == 'up':
                    print("✅ Django target в Prometheus: UP")
                else:
                    print(f"❌ Django target в Prometheus: {health}")
                    return False
            else:
                print("❌ Django target не найден в Prometheus")
                return False
                
            # Проверяем метрики
            metrics_response = requests.get("http://localhost:9090/api/v1/query?query=fraud_detection_transactions_total", timeout=10)
            if metrics_response.status_code == 200:
                metrics_data = metrics_response.json()
                if metrics_data.get('data', {}).get('result'):
                    print("✅ Метрики fraud_detection найдены в Prometheus")
                else:
                    print("⚠️  Метрики fraud_detection не найдены в Prometheus")
            
            return True
        else:
            print(f"❌ Prometheus API: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Prometheus: {e}")
        return False

def test_grafana():
    """Тестирование Grafana"""
    print("\n📈 Тестирование Grafana...")
    
    try:
        # Проверяем доступность
        response = requests.get("http://localhost:3000/api/health", timeout=10)
        if response.status_code == 200:
            print("✅ Grafana доступен")
            
            # Проверяем дашборды
            dashboards_url = "http://localhost:3000/api/search?type=dash-db"
            headers = {
                'Authorization': 'Basic YWRtaW46YWRtaW4='  # admin:admin в base64
            }
            
            response = requests.get(dashboards_url, headers=headers, timeout=10)
            if response.status_code == 200:
                dashboards = response.json()
                print(f"📊 Найдено дашбордов: {len(dashboards)}")
                
                fraud_dashboard = None
                for dashboard in dashboards:
                    title = dashboard.get('title', '')
                    print(f"  📋 {title}")
                    if 'fraud' in title.lower() or 'detection' in title.lower():
                        fraud_dashboard = dashboard
                
                if fraud_dashboard:
                    print("✅ Дашборд Fraud Detection найден")
                else:
                    print("⚠️  Дашборд Fraud Detection не найден")
            
            return True
        else:
            print(f"❌ Grafana недоступен: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Grafana: {e}")
        return False

def generate_test_transactions():
    """Генерация тестовых транзакций"""
    print("\n💳 Генерация тестовых транзакций...")
    
    # Тестовые транзакции
    test_transactions = [
        {
            "correlation_id": "test-fraud-001",
            "amount": 150000.00,  # Высокая сумма - должна быть мошеннической
            "from_account": "suspicious_user",
            "to_account": "merchant_001",
            "transaction_type": "transfer"
        },
        {
            "correlation_id": "test-normal-001", 
            "amount": 500.00,  # Нормальная сумма
            "from_account": "user_001",
            "to_account": "merchant_002",
            "transaction_type": "payment"
        },
        {
            "correlation_id": "test-fraud-002",
            "amount": 75000.00,  # Высокая сумма в ночное время
            "from_account": "fraud_user",
            "to_account": "merchant_003",
            "transaction_type": "transfer"
        },
        {
            "correlation_id": "test-normal-002",
            "amount": 1500.00,  # Нормальная сумма
            "from_account": "user_002", 
            "to_account": "merchant_001",
            "transaction_type": "payment"
        }
    ]
    
    for i, transaction in enumerate(test_transactions, 1):
        try:
            print(f"📤 Отправка транзакции {i}/4: {transaction['correlation_id']}")
            response = requests.post(
                "http://localhost:8000/api/transactions",
                json=transaction,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ Транзакция {transaction['correlation_id']} отправлена")
            else:
                print(f"❌ Ошибка транзакции {transaction['correlation_id']}: {response.status_code}")
                print(f"   Ответ: {response.text}")
                
        except Exception as e:
            print(f"❌ Ошибка отправки транзакции {transaction['correlation_id']}: {e}")
        
        # Небольшая задержка между транзакциями
        time.sleep(1)
    
    print("✅ Генерация тестовых транзакций завершена")

def test_telegram_notifications():
    """Тестирование уведомлений в Telegram"""
    print("\n📱 Тестирование Telegram уведомлений...")
    
    # Простое тестовое сообщение
    test_message = """
🚨 ТЕСТ СИСТЕМЫ ОБНАРУЖЕНИЯ МОШЕННИЧЕСТВА

💳 Транзакция: test-fraud-001
💰 Сумма: 150000.00 
👤 От: suspicious_user
👥 Кому: merchant_001
🕐 Время: 2024-01-01 12:00:00

📋 Сработавшие правила:
• Высокая сумма транзакции
• Подозрительные аккаунты

✅ Система уведомлений работает корректно!
    """
    
    try:
        # Отправляем тестовое сообщение
        bot_token = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
        chat_id = "-1002959475162"
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            'chat_id': chat_id,
            'text': test_message,
            'parse_mode': 'HTML'
        }
        
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        
        result = response.json()
        if result.get('ok'):
            print("✅ Тестовое уведомление отправлено в Telegram")
            print(f"📨 ID сообщения: {result['result']['message_id']}")
        else:
            print(f"❌ Ошибка отправки: {result}")
            
    except Exception as e:
        print(f"❌ Ошибка Telegram уведомления: {e}")

def main():
    """Основная функция тестирования"""
    print("🚀 Тестирование системы мониторинга")
    print("=" * 60)
    
    # Тестируем компоненты
    django_ok = test_django_metrics()
    prometheus_ok = test_prometheus()
    grafana_ok = test_grafana()
    
    if django_ok:
        # Генерируем тестовые транзакции
        generate_test_transactions()
        
        # Тестируем Telegram
        test_telegram_notifications()
    
    print("\n" + "=" * 60)
    print("📋 Результаты тестирования:")
    print(f"📊 Django Metrics: {'✅' if django_ok else '❌'}")
    print(f"🔍 Prometheus: {'✅' if prometheus_ok else '❌'}")
    print(f"📈 Grafana: {'✅' if grafana_ok else '❌'}")
    
    all_ok = django_ok and prometheus_ok and grafana_ok
    
    if all_ok:
        print("\n🎉 Все компоненты работают корректно!")
        print("\n📋 Доступные интерфейсы:")
        print("• Django Admin: http://localhost:8000/admin/ (admin/admin123)")
        print("• Django Metrics: http://localhost:8000/metrics")
        print("• Prometheus: http://localhost:9090")
        print("• Grafana: http://localhost:3000 (admin/admin)")
        print("\n💡 Проверьте:")
        print("• В Prometheus должны быть метрики fraud_detection_*")
        print("• В Grafana должен быть дашборд 'Fraud Detection System'")
        print("• В Telegram канале должно прийти тестовое сообщение")
    else:
        print("\n❌ Некоторые компоненты требуют внимания")

if __name__ == "__main__":
    main()


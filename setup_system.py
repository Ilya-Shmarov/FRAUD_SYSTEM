#!/usr/bin/env python3
"""
Полная настройка системы мониторинга
"""
import os
import sys
import django
import requests
import time
from pathlib import Path

# Добавляем путь к проекту
sys.path.append(str(Path(__file__).parent))

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from django.contrib.auth.models import User
from django.core.management import execute_from_command_line

def wait_for_services():
    """Ожидание запуска сервисов"""
    print("⏳ Ожидание запуска сервисов...")
    
    services = [
        ("http://localhost:8000/metrics", "Django"),
        ("http://localhost:9090", "Prometheus"),
        ("http://localhost:3000", "Grafana")
    ]
    
    for url, name in services:
        print(f"🔍 Проверка {name}...")
        for i in range(30):  # 30 попыток по 2 секунды = 1 минута
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    print(f"✅ {name} готов")
                    break
            except:
                pass
            time.sleep(2)
        else:
            print(f"❌ {name} не отвечает")

def setup_database():
    """Настройка базы данных"""
    print("\n🗄️ Настройка базы данных...")
    
    try:
        # Миграции
        print("📦 Выполнение миграций...")
        execute_from_command_line(['manage.py', 'migrate'])
        print("✅ Миграции выполнены")
        
        # Создание суперпользователя
        print("👤 Создание суперпользователя...")
        username = 'admin'
        password = 'admin123'
        
        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(
                username=username,
                email='admin@example.com',
                password=password
            )
            print(f"✅ Суперпользователь создан: {username}/{password}")
        else:
            print(f"✅ Суперпользователь уже существует: {username}")
            
    except Exception as e:
        print(f"❌ Ошибка настройки БД: {e}")

def test_metrics():
    """Тестирование метрик"""
    print("\n📊 Тестирование метрик...")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            print("✅ Метрики работают")
            
            # Проверяем ключевые метрики
            metrics_text = response.text
            key_metrics = [
                "fraud_detection_transactions_total",
                "fraud_detection_fraud_transactions_total",
                "http_requests_total"
            ]
            
            for metric in key_metrics:
                if metric in metrics_text:
                    print(f"✅ Найдена метрика: {metric}")
                else:
                    print(f"⚠️  Метрика не найдена: {metric}")
        else:
            print(f"❌ Ошибка метрик: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Ошибка тестирования метрик: {e}")

def test_prometheus():
    """Тестирование Prometheus"""
    print("\n🔍 Тестирование Prometheus...")
    
    try:
        # Проверяем targets
        response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
        if response.status_code == 200:
            data = response.json()
            targets = data.get('data', {}).get('activeTargets', [])
            
            for target in targets:
                job = target.get('labels', {}).get('job', 'unknown')
                health = target.get('health', 'unknown')
                print(f"📡 {job}: {health}")
                
                if health == 'up':
                    print(f"✅ {job} работает")
                else:
                    print(f"❌ {job} не работает")
        else:
            print(f"❌ Ошибка Prometheus API: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Ошибка тестирования Prometheus: {e}")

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
                
                for dashboard in dashboards:
                    title = dashboard.get('title', 'Unknown')
                    print(f"  📋 {title}")
            else:
                print("⚠️  Не удалось получить список дашбордов")
        else:
            print(f"❌ Grafana недоступен: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Ошибка тестирования Grafana: {e}")

def main():
    """Основная функция"""
    print("🚀 Полная настройка системы мониторинга")
    print("=" * 60)
    
    # Ожидание сервисов
    wait_for_services()
    
    # Настройка БД
    setup_database()
    
    # Тестирование компонентов
    test_metrics()
    test_prometheus()
    test_grafana()
    
    print("\n" + "=" * 60)
    print("🎉 Настройка завершена!")
    print("\n📋 Доступные интерфейсы:")
    print("• Django Admin: http://localhost:8000/admin/ (admin/admin123)")
    print("• Django Metrics: http://localhost:8000/metrics")
    print("• Prometheus: http://localhost:9090")
    print("• Grafana: http://localhost:3000 (admin/admin)")
    print("\n📊 В Grafana должен быть дашборд 'Fraud Detection System'")
    print("📈 В Prometheus должны быть метрики fraud_detection_*")

if __name__ == "__main__":
    main()


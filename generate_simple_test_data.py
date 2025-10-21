#!/usr/bin/env python3
"""
Простая генерация тестовых данных без Django
"""
import requests
import random
import time
from datetime import datetime, timedelta

def generate_http_requests():
    """Генерация HTTP запросов для метрик"""
    print("🌐 Генерация HTTP запросов...")
    
    # Список эндпоинтов для тестирования
    endpoints = [
        "http://localhost:8000/metrics",
        "http://localhost:8000/admin/",
        "http://localhost:8000/api/transactions"
    ]
    
    # Генерируем запросы
    for i in range(50):
        try:
            endpoint = random.choice(endpoints)
            response = requests.get(endpoint, timeout=5)
            print(f"📡 Запрос {i+1}/50: {endpoint} -> {response.status_code}")
        except Exception as e:
            print(f"❌ Ошибка запроса {i+1}: {e}")
        
        # Небольшая задержка между запросами
        time.sleep(0.1)
    
    print("✅ HTTP запросы сгенерированы")

def test_metrics_endpoint():
    """Тестирование endpoint метрик"""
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
    print("🚀 Простая генерация тестовых данных")
    print("=" * 60)
    
    # Тестируем компоненты
    test_metrics_endpoint()
    test_prometheus()
    test_grafana()
    
    # Генерируем HTTP запросы
    generate_http_requests()
    
    print("\n" + "=" * 60)
    print("🎉 Тестовые данные сгенерированы!")
    print("\n📊 Теперь в системе есть HTTP метрики для мониторинга")
    print("\n🔍 Проверьте:")
    print("• Prometheus: http://localhost:9090")
    print("• Grafana: http://localhost:3000")
    print("• Django Metrics: http://localhost:8000/metrics")

if __name__ == "__main__":
    main()


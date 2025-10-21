#!/usr/bin/env python3
"""
Скрипт для настройки и тестирования мониторинга
"""
import os
import sys
import time
import requests
from pathlib import Path

def check_service_health(service_name, url, timeout=30):
    """Проверка доступности сервиса"""
    print(f"🔍 Проверка {service_name}...")
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {service_name} доступен по адресу {url}")
                return True
        except requests.exceptions.RequestException:
            pass
        
        time.sleep(2)
    
    print(f"❌ {service_name} недоступен после {timeout} секунд")
    return False

def test_prometheus_metrics():
    """Тестирование метрик Prometheus"""
    print("\n📊 Тестирование метрик Prometheus...")
    
    try:
        # Проверяем метрики Django
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            metrics = response.text
            print("✅ Метрики Django доступны")
            
            # Проверяем наличие ключевых метрик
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
        else:
            print(f"❌ Ошибка получения метрик: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Ошибка при тестировании метрик: {e}")

def test_grafana_dashboard():
    """Тестирование дашборда Grafana"""
    print("\n📈 Тестирование дашборда Grafana...")
    
    try:
        # Проверяем доступность Grafana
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
                print(f"✅ Найдено дашбордов: {len(dashboards)}")
                
                for dashboard in dashboards:
                    print(f"  📊 {dashboard.get('title', 'Unknown')}")
            else:
                print("⚠️  Не удалось получить список дашбордов")
        else:
            print(f"❌ Grafana недоступен: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Ошибка при тестировании Grafana: {e}")

def main():
    """Основная функция"""
    print("🚀 Настройка и тестирование системы мониторинга")
    print("=" * 60)
    
    # Проверяем доступность сервисов
    services = [
        ("Django App", "http://localhost:8000/metrics"),
        ("Prometheus", "http://localhost:9090/-/healthy"),
        ("Grafana", "http://localhost:3000/api/health")
    ]
    
    all_services_up = True
    for service_name, url in services:
        if not check_service_health(service_name, url):
            all_services_up = False
    
    if not all_services_up:
        print("\n❌ Не все сервисы доступны. Запустите docker-compose up -d")
        return
    
    # Тестируем метрики
    test_prometheus_metrics()
    
    # Тестируем Grafana
    test_grafana_dashboard()
    
    print("\n" + "=" * 60)
    print("📋 Инструкции по использованию:")
    print("1. Prometheus: http://localhost:9090")
    print("2. Grafana: http://localhost:3000 (admin/admin)")
    print("3. Django метрики: http://localhost:8000/metrics")
    print("4. Для тестирования Telegram: python test_telegram_notifications.py")
    
    print("\n🎯 Что должно отображаться:")
    print("• В Prometheus: метрики fraud_detection_* и http_*")
    print("• В Grafana: дашборд 'Fraud Detection System' с графиками")
    print("• Графики: статистика транзакций, суммы, RPS, время ответа")

if __name__ == "__main__":
    main()


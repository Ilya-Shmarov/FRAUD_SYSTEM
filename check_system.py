#!/usr/bin/env python3
"""
Проверка системы мониторинга
"""
import requests
import time

def check_url(url, name, timeout=5):
    """Проверка доступности URL"""
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            print(f"✅ {name}: OK")
            return True
        else:
            print(f"❌ {name}: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ {name}: {e}")
        return False

def main():
    print("🔍 Проверка системы мониторинга")
    print("=" * 50)
    
    # Проверяем сервисы
    services = [
        ("http://localhost:8000/metrics", "Django Metrics"),
        ("http://localhost:9090", "Prometheus"),
        ("http://localhost:3000", "Grafana")
    ]
    
    all_ok = True
    for url, name in services:
        if not check_url(url, name):
            all_ok = False
    
    print("\n" + "=" * 50)
    if all_ok:
        print("🎉 Все сервисы работают!")
        print("\n📋 Доступные интерфейсы:")
        print("• Django метрики: http://localhost:8000/metrics")
        print("• Prometheus: http://localhost:9090")
        print("• Grafana: http://localhost:3000 (admin/admin)")
        print("\n📊 В Grafana должен быть дашборд 'Fraud Detection System'")
        print("📈 В Prometheus должны быть метрики fraud_detection_*")
    else:
        print("❌ Некоторые сервисы недоступны")
        print("💡 Запустите: docker-compose up -d")

if __name__ == "__main__":
    main()


#!/usr/bin/env python3
"""
Финальная проверка всей системы мониторинга
"""
import requests
import time

def check_service(url, name, timeout=10):
    """Проверка сервиса"""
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

def check_metrics():
    """Проверка метрик Django"""
    print("\n📊 Проверка метрик Django...")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            metrics = response.text
            
            # Проверяем ключевые метрики
            key_metrics = [
                "fraud_detection_transactions_total",
                "fraud_detection_fraud_transactions_total", 
                "fraud_detection_processed_transactions_total",
                "fraud_detection_blocked_transactions_total",
                "fraud_detection_total_amount",
                "fraud_detection_fraud_amount",
                "http_requests_total",
                "http_request_duration_seconds"
            ]
            
            found_metrics = []
            for metric in key_metrics:
                if metric in metrics:
                    found_metrics.append(metric)
                    print(f"✅ {metric}")
                else:
                    print(f"❌ {metric} - не найдена")
            
            print(f"\n📈 Найдено метрик: {len(found_metrics)}/{len(key_metrics)}")
            return len(found_metrics) >= len(key_metrics) // 2  # Хотя бы половина
            
        else:
            print(f"❌ Ошибка получения метрик: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка проверки метрик: {e}")
        return False

def check_prometheus():
    """Проверка Prometheus"""
    print("\n🔍 Проверка Prometheus...")
    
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
                    return True
                else:
                    print(f"❌ Django target в Prometheus: {health}")
                    return False
            else:
                print("❌ Django target не найден в Prometheus")
                return False
        else:
            print(f"❌ Ошибка Prometheus API: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка проверки Prometheus: {e}")
        return False

def check_grafana():
    """Проверка Grafana"""
    print("\n📈 Проверка Grafana...")
    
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
                    return True
                else:
                    print("⚠️  Дашборд Fraud Detection не найден")
                    return False
            else:
                print(f"❌ Ошибка получения дашбордов: {response.status_code}")
                return False
        else:
            print(f"❌ Grafana недоступен: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка проверки Grafana: {e}")
        return False

def check_admin():
    """Проверка Django Admin"""
    print("\n👤 Проверка Django Admin...")
    
    try:
        response = requests.get("http://localhost:8000/admin/", timeout=10)
        if response.status_code == 200:
            print("✅ Django Admin доступен")
            return True
        else:
            print(f"❌ Django Admin недоступен: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Ошибка проверки Django Admin: {e}")
        return False

def main():
    """Основная функция"""
    print("🔍 Финальная проверка системы мониторинга")
    print("=" * 60)
    
    # Проверяем основные сервисы
    services_ok = True
    services_ok &= check_service("http://localhost:8000/metrics", "Django Metrics")
    services_ok &= check_service("http://localhost:9090", "Prometheus")
    services_ok &= check_service("http://localhost:3000", "Grafana")
    
    if not services_ok:
        print("\n❌ Не все сервисы доступны. Запустите: docker-compose up -d")
        return
    
    # Детальная проверка компонентов
    metrics_ok = check_metrics()
    prometheus_ok = check_prometheus()
    grafana_ok = check_grafana()
    admin_ok = check_admin()
    
    print("\n" + "=" * 60)
    print("📋 Результаты проверки:")
    print(f"📊 Django Metrics: {'✅' if metrics_ok else '❌'}")
    print(f"🔍 Prometheus: {'✅' if prometheus_ok else '❌'}")
    print(f"📈 Grafana: {'✅' if grafana_ok else '❌'}")
    print(f"👤 Django Admin: {'✅' if admin_ok else '❌'}")
    
    all_ok = metrics_ok and prometheus_ok and grafana_ok and admin_ok
    
    if all_ok:
        print("\n🎉 Все компоненты работают корректно!")
        print("\n📋 Доступные интерфейсы:")
        print("• Django Admin: http://localhost:8000/admin/ (admin/admin123)")
        print("• Django Metrics: http://localhost:8000/metrics")
        print("• Prometheus: http://localhost:9090")
        print("• Grafana: http://localhost:3000 (admin/admin)")
        print("\n📊 В Grafana должен быть дашборд 'Fraud Detection System'")
        print("📈 В Prometheus должны быть метрики fraud_detection_*")
        print("\n💡 Для генерации тестовых данных запустите: python generate_test_data.py")
    else:
        print("\n❌ Некоторые компоненты требуют внимания")
        print("💡 Проверьте логи: docker-compose logs")

if __name__ == "__main__":
    main()


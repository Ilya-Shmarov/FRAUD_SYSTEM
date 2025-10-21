#!/usr/bin/env python3
"""
Диагностика и исправление проблем Prometheus и Grafana
"""
import requests
import json
import time

def check_django_metrics():
    """Проверка метрик Django"""
    print("🔍 Проверка метрик Django...")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            metrics = response.text
            print("✅ Django метрики доступны")
            
            # Проверяем ключевые метрики
            key_metrics = [
                "fraud_detection_transactions_total",
                "fraud_detection_fraud_transactions_total", 
                "http_requests_total",
                "http_request_duration_seconds"
            ]
            
            found_metrics = []
            for metric in key_metrics:
                if metric in metrics:
                    found_metrics.append(metric)
                    print(f"✅ Найдена метрика: {metric}")
                else:
                    print(f"⚠️  Метрика не найдена: {metric}")
            
            return len(found_metrics) > 0, found_metrics
        else:
            print(f"❌ Django метрики недоступны: HTTP {response.status_code}")
            return False, []
    except Exception as e:
        print(f"❌ Ошибка проверки Django метрик: {e}")
        return False, []

def check_prometheus_targets():
    """Проверка targets в Prometheus"""
    print("\n🔍 Проверка targets в Prometheus...")
    
    try:
        response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
        if response.status_code == 200:
            data = response.json()
            targets = data.get('data', {}).get('activeTargets', [])
            
            print(f"✅ Найдено targets: {len(targets)}")
            
            django_target = None
            for target in targets:
                job = target.get('labels', {}).get('job', '')
                health = target.get('health', 'unknown')
                last_error = target.get('lastError', '')
                
                print(f"📊 Target: {job} - Status: {health}")
                
                if job == 'django':
                    django_target = target
                    if health == 'up':
                        print("✅ Django target в Prometheus: UP")
                    else:
                        print(f"❌ Django target в Prometheus: {health}")
                        if last_error:
                            print(f"   Ошибка: {last_error}")
            
            return django_target is not None, django_target
        else:
            print(f"❌ Prometheus API недоступен: HTTP {response.status_code}")
            return False, None
    except Exception as e:
        print(f"❌ Ошибка проверки Prometheus: {e}")
        return False, None

def check_prometheus_metrics():
    """Проверка метрик в Prometheus"""
    print("\n🔍 Проверка метрик в Prometheus...")
    
    try:
        # Проверяем основные метрики
        queries = [
            "fraud_detection_transactions_total",
            "fraud_detection_fraud_transactions_total",
            "http_requests_total",
            "up"
        ]
        
        found_metrics = []
        for query in queries:
            url = f"http://localhost:9090/api/v1/query?query={query}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                result = data.get('data', {}).get('result', [])
                
                if result:
                    value = result[0].get('value', [1, '0'])[1]
                    print(f"✅ {query} = {value}")
                    found_metrics.append(query)
                else:
                    print(f"⚠️  {query}: нет данных")
            else:
                print(f"❌ Ошибка запроса {query}: {response.status_code}")
        
        return len(found_metrics) > 0, found_metrics
    except Exception as e:
        print(f"❌ Ошибка проверки метрик Prometheus: {e}")
        return False, []

def check_grafana_connection():
    """Проверка подключения Grafana"""
    print("\n🔍 Проверка Grafana...")
    
    try:
        # Проверяем доступность
        response = requests.get("http://localhost:3000/api/health", timeout=10)
        if response.status_code == 200:
            print("✅ Grafana доступен")
            
            # Проверяем источники данных
            headers = {
                'Authorization': 'Basic YWRtaW46YWRtaW4=',  # admin:admin
                'Content-Type': 'application/json'
            }
            
            response = requests.get("http://localhost:3000/api/datasources", headers=headers, timeout=10)
            if response.status_code == 200:
                datasources = response.json()
                print(f"✅ Найдено источников данных: {len(datasources)}")
                
                prometheus_ds = None
                for ds in datasources:
                    name = ds.get('name', '')
                    ds_type = ds.get('type', '')
                    print(f"📊 Источник данных: {name} ({ds_type})")
                    
                    if ds_type == 'prometheus':
                        prometheus_ds = ds
                        print("✅ Prometheus источник данных найден")
                
                if not prometheus_ds:
                    print("⚠️  Prometheus источник данных не найден")
                    return False, None
                
                return True, prometheus_ds
            else:
                print(f"❌ Ошибка получения источников данных: {response.status_code}")
                return False, None
        else:
            print(f"❌ Grafana недоступен: {response.status_code}")
            return False, None
    except Exception as e:
        print(f"❌ Ошибка проверки Grafana: {e}")
        return False, None

def test_grafana_query():
    """Тестирование запроса в Grafana"""
    print("\n🔍 Тестирование запроса в Grafana...")
    
    try:
        headers = {
            'Authorization': 'Basic YWRtaW46YWRtaW4=',
            'Content-Type': 'application/json'
        }
        
        # Тестируем запрос к Prometheus через Grafana
        query_data = {
            "expr": "fraud_detection_transactions_total",
            "datasource": {"type": "prometheus", "uid": "prometheus"}
        }
        
        response = requests.post(
            "http://localhost:3000/api/ds/query",
            json=query_data,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Запрос к Prometheus через Grafana успешен")
            return True
        else:
            print(f"❌ Ошибка запроса в Grafana: {response.status_code}")
            print(f"   Ответ: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Ошибка тестирования Grafana: {e}")
        return False

def generate_test_data():
    """Генерация тестовых данных для метрик"""
    print("\n📊 Генерация тестовых данных...")
    
    try:
        # Делаем несколько запросов к Django для генерации метрик
        endpoints = [
            "http://localhost:8000/metrics",
            "http://localhost:8000/admin/",
            "http://localhost:8000/api/transactions"
        ]
        
        for i, endpoint in enumerate(endpoints, 1):
            try:
                response = requests.get(endpoint, timeout=5)
                print(f"✅ Запрос {i}/3: {endpoint} - {response.status_code}")
            except:
                print(f"⚠️  Запрос {i}/3: {endpoint} - недоступен")
        
        print("✅ Тестовые данные сгенерированы")
        return True
    except Exception as e:
        print(f"❌ Ошибка генерации тестовых данных: {e}")
        return False

def create_grafana_dashboard():
    """Создание дашборда в Grafana"""
    print("\n📈 Создание дашборда в Grafana...")
    
    try:
        headers = {
            'Authorization': 'Basic YWRtaW46YWRtaW4=',
            'Content-Type': 'application/json'
        }
        
        # Простой дашборд
        dashboard = {
            "dashboard": {
                "title": "Fraud Detection System",
                "panels": [
                    {
                        "title": "Total Transactions",
                        "type": "stat",
                        "targets": [
                            {
                                "expr": "fraud_detection_transactions_total",
                                "datasource": {"type": "prometheus"}
                            }
                        ],
                        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0}
                    },
                    {
                        "title": "Fraud Transactions",
                        "type": "stat", 
                        "targets": [
                            {
                                "expr": "fraud_detection_fraud_transactions_total",
                                "datasource": {"type": "prometheus"}
                            }
                        ],
                        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 0}
                    }
                ]
            }
        }
        
        response = requests.post(
            "http://localhost:3000/api/dashboards/db",
            json=dashboard,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Дашборд создан в Grafana")
            return True
        else:
            print(f"❌ Ошибка создания дашборда: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Ошибка создания дашборда: {e}")
        return False

def main():
    """Основная функция диагностики"""
    print("🚀 Диагностика системы мониторинга")
    print("=" * 60)
    
    # 1. Проверяем Django метрики
    django_ok, django_metrics = check_django_metrics()
    
    # 2. Проверяем Prometheus targets
    prometheus_targets_ok, django_target = check_prometheus_targets()
    
    # 3. Проверяем метрики в Prometheus
    prometheus_metrics_ok, prometheus_metrics = check_prometheus_metrics()
    
    # 4. Проверяем Grafana
    grafana_ok, prometheus_ds = check_grafana_connection()
    
    # 5. Генерируем тестовые данные
    if django_ok:
        generate_test_data()
    
    # 6. Тестируем Grafana запросы
    if grafana_ok:
        test_grafana_query()
        create_grafana_dashboard()
    
    # Результаты
    print("\n" + "=" * 60)
    print("📋 Результаты диагностики:")
    print(f"Django метрики: {'✅' if django_ok else '❌'}")
    print(f"Prometheus targets: {'✅' if prometheus_targets_ok else '❌'}")
    print(f"Prometheus метрики: {'✅' if prometheus_metrics_ok else '❌'}")
    print(f"Grafana: {'✅' if grafana_ok else '❌'}")
    
    if django_ok and prometheus_targets_ok and prometheus_metrics_ok and grafana_ok:
        print("\n🎉 Все компоненты работают корректно!")
        print("\n📋 Как использовать:")
        print("1. Prometheus: http://localhost:9090")
        print("   - Status → Targets - проверка источников данных")
        print("   - Graph - запросы метрик")
        print("   - Alerts - настройка алертов")
        print("\n2. Grafana: http://localhost:3000 (admin/admin)")
        print("   - Dashboards - просмотр дашбордов")
        print("   - Data Sources - настройка источников")
        print("   - Explore - исследование данных")
    else:
        print("\n❌ Некоторые компоненты требуют внимания")
        print("\n🔧 Рекомендации:")
        if not django_ok:
            print("- Проверьте Django: http://localhost:8000/metrics")
        if not prometheus_targets_ok:
            print("- Проверьте конфигурацию Prometheus")
        if not prometheus_metrics_ok:
            print("- Проверьте подключение Django к Prometheus")
        if not grafana_ok:
            print("- Проверьте Grafana: http://localhost:3000")

if __name__ == "__main__":
    main()

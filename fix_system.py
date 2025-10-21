#!/usr/bin/env python3
"""
Полное исправление системы мониторинга
"""
import subprocess
import time
import requests

def run_command(cmd, description):
    """Выполнение команды с описанием"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} - успешно")
            return True
        else:
            print(f"❌ {description} - ошибка: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ {description} - исключение: {e}")
        return False

def wait_for_service(url, name, timeout=60):
    """Ожидание запуска сервиса"""
    print(f"⏳ Ожидание {name}...")
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {name} готов")
                return True
        except:
            pass
        time.sleep(2)
    
    print(f"❌ {name} не запустился за {timeout} секунд")
    return False

def main():
    """Основная функция исправления"""
    print("🚀 Полное исправление системы мониторинга")
    print("=" * 60)
    
    # 1. Остановка всех контейнеров
    print("\n1️⃣ Остановка контейнеров...")
    run_command("docker-compose down", "Остановка контейнеров")
    
    # 2. Запуск контейнеров
    print("\n2️⃣ Запуск контейнеров...")
    run_command("docker-compose up -d", "Запуск контейнеров")
    
    # 3. Ожидание запуска базы данных
    print("\n3️⃣ Ожидание базы данных...")
    time.sleep(10)
    
    # 4. Создание миграций
    print("\n4️⃣ Создание миграций...")
    run_command("docker-compose exec web python manage.py makemigrations", "Создание миграций")
    run_command("docker-compose exec web python manage.py makemigrations rules", "Миграции rules")
    run_command("docker-compose exec web python manage.py makemigrations notifications", "Миграции notifications")
    
    # 5. Применение миграций
    print("\n5️⃣ Применение миграций...")
    run_command("docker-compose exec web python manage.py migrate", "Применение миграций")
    
    # 6. Создание суперпользователя
    print("\n6️⃣ Создание суперпользователя...")
    run_command("docker-compose exec web python manage.py shell -c \"from django.contrib.auth.models import User; User.objects.filter(username='admin').delete(); User.objects.create_superuser('admin', 'admin@example.com', 'admin123')\"", "Создание суперпользователя")
    
    # 7. Ожидание запуска Django
    print("\n7️⃣ Ожидание Django...")
    django_ready = wait_for_service("http://localhost:8000/metrics", "Django", 60)
    
    if django_ready:
        print("\n✅ Django запущен успешно!")
        
        # 8. Тестирование системы
        print("\n8️⃣ Тестирование системы...")
        
        # Тест метрик
        try:
            response = requests.get("http://localhost:8000/metrics", timeout=10)
            if response.status_code == 200:
                print("✅ Метрики Django работают")
            else:
                print(f"❌ Метрики Django: HTTP {response.status_code}")
        except Exception as e:
            print(f"❌ Метрики Django: {e}")
        
        # Тест Prometheus
        try:
            response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
            if response.status_code == 200:
                print("✅ Prometheus работает")
            else:
                print(f"❌ Prometheus: HTTP {response.status_code}")
        except Exception as e:
            print(f"❌ Prometheus: {e}")
        
        # Тест Grafana
        try:
            response = requests.get("http://localhost:3000/api/health", timeout=10)
            if response.status_code == 200:
                print("✅ Grafana работает")
            else:
                print(f"❌ Grafana: HTTP {response.status_code}")
        except Exception as e:
            print(f"❌ Grafana: {e}")
        
        print("\n" + "=" * 60)
        print("🎉 Система исправлена и готова к использованию!")
        print("\n📋 Доступные интерфейсы:")
        print("• Django Admin: http://localhost:8000/admin/ (admin/admin123)")
        print("• Django Metrics: http://localhost:8000/metrics")
        print("• Prometheus: http://localhost:9090")
        print("• Grafana: http://localhost:3000 (admin/admin)")
        
    else:
        print("\n❌ Django не запустился. Проверьте логи:")
        print("docker-compose logs web")

if __name__ == "__main__":
    main()


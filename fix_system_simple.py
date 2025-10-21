#!/usr/bin/env python3
"""
Simple system fix script
"""
import subprocess
import time
import requests

def run_command(cmd, description):
    """Execute command with description"""
    print(f"Executing: {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"OK: {description}")
            return True
        else:
            print(f"ERROR: {description} - {result.stderr}")
            return False
    except Exception as e:
        print(f"ERROR: {description} - {e}")
        return False

def wait_for_service(url, name, timeout=60):
    """Wait for service to start"""
    print(f"Waiting for {name}...")
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"OK: {name} ready")
                return True
        except:
            pass
        time.sleep(2)
    
    print(f"ERROR: {name} not started in {timeout} seconds")
    return False

def main():
    """Main fix function"""
    print("Fixing monitoring system")
    print("=" * 60)
    
    # 1. Stop containers
    print("\n1. Stopping containers...")
    run_command("docker-compose down", "Stop containers")
    
    # 2. Start containers
    print("\n2. Starting containers...")
    run_command("docker-compose up -d", "Start containers")
    
    # 3. Wait for database
    print("\n3. Waiting for database...")
    time.sleep(15)
    
    # 4. Create migrations
    print("\n4. Creating migrations...")
    run_command("docker-compose exec web python manage.py makemigrations", "Create migrations")
    run_command("docker-compose exec web python manage.py makemigrations rules", "Rules migrations")
    run_command("docker-compose exec web python manage.py makemigrations notifications", "Notifications migrations")
    
    # 5. Apply migrations
    print("\n5. Applying migrations...")
    run_command("docker-compose exec web python manage.py migrate", "Apply migrations")
    
    # 6. Create superuser
    print("\n6. Creating superuser...")
    run_command("docker-compose exec web python manage.py shell -c \"from django.contrib.auth.models import User; User.objects.filter(username='admin').delete(); User.objects.create_superuser('admin', 'admin@example.com', 'admin123')\"", "Create superuser")
    
    # 7. Wait for Django
    print("\n7. Waiting for Django...")
    django_ready = wait_for_service("http://localhost:8000/metrics", "Django", 60)
    
    if django_ready:
        print("\nOK: Django started successfully!")
        
        # 8. Test system
        print("\n8. Testing system...")
        
        # Test metrics
        try:
            response = requests.get("http://localhost:8000/metrics", timeout=10)
            if response.status_code == 200:
                print("OK: Django metrics working")
            else:
                print(f"ERROR: Django metrics: HTTP {response.status_code}")
        except Exception as e:
            print(f"ERROR: Django metrics: {e}")
        
        # Test Prometheus
        try:
            response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
            if response.status_code == 200:
                print("OK: Prometheus working")
            else:
                print(f"ERROR: Prometheus: HTTP {response.status_code}")
        except Exception as e:
            print(f"ERROR: Prometheus: {e}")
        
        # Test Grafana
        try:
            response = requests.get("http://localhost:3000/api/health", timeout=10)
            if response.status_code == 200:
                print("OK: Grafana working")
            else:
                print(f"ERROR: Grafana: HTTP {response.status_code}")
        except Exception as e:
            print(f"ERROR: Grafana: {e}")
        
        print("\n" + "=" * 60)
        print("System fixed and ready!")
        print("\nAvailable interfaces:")
        print("• Django Admin: http://localhost:8000/admin/ (admin/admin123)")
        print("• Django Metrics: http://localhost:8000/metrics")
        print("• Prometheus: http://localhost:9090")
        print("• Grafana: http://localhost:3000 (admin/admin)")
        
    else:
        print("\nERROR: Django not started. Check logs:")
        print("docker-compose logs web")

if __name__ == "__main__":
    main()


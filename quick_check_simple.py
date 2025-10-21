#!/usr/bin/env python3
"""
Simple quick system check
"""
import requests
import json

def check_system():
    """Quick system check"""
    print("Quick system check")
    print("=" * 40)
    
    # Check Django metrics
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=5)
        if response.status_code == 200:
            metrics = response.text
            if "fraud_detection_transactions_total" in metrics:
                print("OK: Django metrics working")
            else:
                print("ERROR: Django metrics - no fraud detection metrics")
        else:
            print(f"ERROR: Django metrics - HTTP {response.status_code}")
    except Exception as e:
        print(f"ERROR: Django metrics - {e}")
    
    # Check Prometheus
    try:
        response = requests.get("http://localhost:9090/api/v1/query?query=fraud_detection_transactions_total", timeout=5)
        if response.status_code == 200:
            data = response.json()
            result = data.get('data', {}).get('result', [])
            if result:
                value = result[0].get('value', [1, '0'])[1]
                print(f"OK: Prometheus working (transactions: {value})")
            else:
                print("ERROR: Prometheus - no data")
        else:
            print(f"ERROR: Prometheus - HTTP {response.status_code}")
    except Exception as e:
        print(f"ERROR: Prometheus - {e}")
    
    # Check Grafana
    try:
        response = requests.get("http://localhost:3000/api/health", timeout=5)
        if response.status_code == 200:
            print("OK: Grafana working")
        else:
            print(f"ERROR: Grafana - HTTP {response.status_code}")
    except Exception as e:
        print(f"ERROR: Grafana - {e}")
    
    print("\n" + "=" * 40)
    print("System check completed!")
    print("\nAccess URLs:")
    print("• Django Admin: http://localhost:8000/admin/ (admin/admin123)")
    print("• Django Metrics: http://localhost:8000/metrics")
    print("• Prometheus: http://localhost:9090")
    print("• Grafana: http://localhost:3000 (admin/admin)")

if __name__ == "__main__":
    check_system()

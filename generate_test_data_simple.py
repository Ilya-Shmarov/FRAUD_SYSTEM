#!/usr/bin/env python3
"""
Simple test data generation without Django
"""
import requests
import random
import time

def generate_http_requests():
    """Generate HTTP requests for metrics"""
    print("Generating HTTP requests...")
    
    endpoints = [
        "http://localhost:8000/metrics",
        "http://localhost:8000/admin/",
        "http://localhost:8000/api/transactions"
    ]
    
    for i in range(50):
        try:
            endpoint = random.choice(endpoints)
            response = requests.get(endpoint, timeout=5)
            print(f"Request {i+1}/50: {endpoint} -> {response.status_code}")
        except Exception as e:
            print(f"Error request {i+1}: {e}")
        
        time.sleep(0.1)
    
    print("HTTP requests generated")

def test_metrics_endpoint():
    """Test metrics endpoint"""
    print("\nTesting metrics...")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            print("OK: Metrics working")
            
            metrics_text = response.text
            key_metrics = [
                "fraud_detection_transactions_total",
                "fraud_detection_fraud_transactions_total",
                "http_requests_total"
            ]
            
            for metric in key_metrics:
                if metric in metrics_text:
                    print(f"OK: Found metric: {metric}")
                else:
                    print(f"WARNING: Metric not found: {metric}")
        else:
            print(f"ERROR: Metrics error: {response.status_code}")
            
    except Exception as e:
        print(f"ERROR: Metrics test error: {e}")

def test_prometheus():
    """Test Prometheus"""
    print("\nTesting Prometheus...")
    
    try:
        response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
        if response.status_code == 200:
            data = response.json()
            targets = data.get('data', {}).get('activeTargets', [])
            
            for target in targets:
                job = target.get('labels', {}).get('job', 'unknown')
                health = target.get('health', 'unknown')
                print(f"Target {job}: {health}")
                
                if health == 'up':
                    print(f"OK: {job} working")
                else:
                    print(f"ERROR: {job} not working")
        else:
            print(f"ERROR: Prometheus API error: {response.status_code}")
            
    except Exception as e:
        print(f"ERROR: Prometheus test error: {e}")

def test_grafana():
    """Test Grafana"""
    print("\nTesting Grafana...")
    
    try:
        response = requests.get("http://localhost:3000/api/health", timeout=10)
        if response.status_code == 200:
            print("OK: Grafana available")
            
            dashboards_url = "http://localhost:3000/api/search?type=dash-db"
            headers = {
                'Authorization': 'Basic YWRtaW46YWRtaW4='
            }
            
            response = requests.get(dashboards_url, headers=headers, timeout=10)
            if response.status_code == 200:
                dashboards = response.json()
                print(f"Found dashboards: {len(dashboards)}")
                
                for dashboard in dashboards:
                    title = dashboard.get('title', 'Unknown')
                    print(f"  Dashboard: {title}")
            else:
                print("WARNING: Could not get dashboards list")
        else:
            print(f"ERROR: Grafana not available: {response.status_code}")
            
    except Exception as e:
        print(f"ERROR: Grafana test error: {e}")

def main():
    """Main function"""
    print("Simple test data generation")
    print("=" * 60)
    
    test_metrics_endpoint()
    test_prometheus()
    test_grafana()
    
    generate_http_requests()
    
    print("\n" + "=" * 60)
    print("Test data generated!")
    print("\nNow system has HTTP metrics for monitoring")
    print("\nCheck:")
    print("• Prometheus: http://localhost:9090")
    print("• Grafana: http://localhost:3000")
    print("• Django Metrics: http://localhost:8000/metrics")

if __name__ == "__main__":
    main()


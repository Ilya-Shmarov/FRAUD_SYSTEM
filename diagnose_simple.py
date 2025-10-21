#!/usr/bin/env python3
"""
Simple diagnosis of Prometheus and Grafana
"""
import requests
import json
import time

def check_django_metrics():
    """Check Django metrics"""
    print("Checking Django metrics...")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            metrics = response.text
            print("OK: Django metrics available")
            
            # Check key metrics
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
                    print(f"OK: Found metric: {metric}")
                else:
                    print(f"WARNING: Metric not found: {metric}")
            
            return len(found_metrics) > 0, found_metrics
        else:
            print(f"ERROR: Django metrics unavailable: HTTP {response.status_code}")
            return False, []
    except Exception as e:
        print(f"ERROR: Django metrics check failed: {e}")
        return False, []

def check_prometheus_targets():
    """Check Prometheus targets"""
    print("\nChecking Prometheus targets...")
    
    try:
        response = requests.get("http://localhost:9090/api/v1/targets", timeout=10)
        if response.status_code == 200:
            data = response.json()
            targets = data.get('data', {}).get('activeTargets', [])
            
            print(f"OK: Found {len(targets)} targets")
            
            django_target = None
            for target in targets:
                job = target.get('labels', {}).get('job', '')
                health = target.get('health', 'unknown')
                last_error = target.get('lastError', '')
                
                print(f"Target: {job} - Status: {health}")
                
                if job == 'django':
                    django_target = target
                    if health == 'up':
                        print("OK: Django target in Prometheus: UP")
                    else:
                        print(f"ERROR: Django target in Prometheus: {health}")
                        if last_error:
                            print(f"   Error: {last_error}")
            
            return django_target is not None, django_target
        else:
            print(f"ERROR: Prometheus API unavailable: HTTP {response.status_code}")
            return False, None
    except Exception as e:
        print(f"ERROR: Prometheus check failed: {e}")
        return False, None

def check_prometheus_metrics():
    """Check metrics in Prometheus"""
    print("\nChecking Prometheus metrics...")
    
    try:
        # Check key metrics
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
                    print(f"OK: {query} = {value}")
                    found_metrics.append(query)
                else:
                    print(f"WARNING: {query}: no data")
            else:
                print(f"ERROR: Query {query}: {response.status_code}")
        
        return len(found_metrics) > 0, found_metrics
    except Exception as e:
        print(f"ERROR: Prometheus metrics check failed: {e}")
        return False, []

def check_grafana_connection():
    """Check Grafana connection"""
    print("\nChecking Grafana...")
    
    try:
        # Check availability
        response = requests.get("http://localhost:3000/api/health", timeout=10)
        if response.status_code == 200:
            print("OK: Grafana available")
            
            # Check data sources
            headers = {
                'Authorization': 'Basic YWRtaW46YWRtaW4=',  # admin:admin
                'Content-Type': 'application/json'
            }
            
            response = requests.get("http://localhost:3000/api/datasources", headers=headers, timeout=10)
            if response.status_code == 200:
                datasources = response.json()
                print(f"OK: Found {len(datasources)} data sources")
                
                prometheus_ds = None
                for ds in datasources:
                    name = ds.get('name', '')
                    ds_type = ds.get('type', '')
                    print(f"Data source: {name} ({ds_type})")
                    
                    if ds_type == 'prometheus':
                        prometheus_ds = ds
                        print("OK: Prometheus data source found")
                
                if not prometheus_ds:
                    print("WARNING: Prometheus data source not found")
                    return False, None
                
                return True, prometheus_ds
            else:
                print(f"ERROR: Data sources API: {response.status_code}")
                return False, None
        else:
            print(f"ERROR: Grafana unavailable: {response.status_code}")
            return False, None
    except Exception as e:
        print(f"ERROR: Grafana check failed: {e}")
        return False, None

def generate_test_data():
    """Generate test data for metrics"""
    print("\nGenerating test data...")
    
    try:
        # Make requests to Django to generate metrics
        endpoints = [
            "http://localhost:8000/metrics",
            "http://localhost:8000/admin/",
            "http://localhost:8000/api/transactions"
        ]
        
        for i, endpoint in enumerate(endpoints, 1):
            try:
                response = requests.get(endpoint, timeout=5)
                print(f"OK: Request {i}/3: {endpoint} - {response.status_code}")
            except:
                print(f"WARNING: Request {i}/3: {endpoint} - unavailable")
        
        print("OK: Test data generated")
        return True
    except Exception as e:
        print(f"ERROR: Test data generation failed: {e}")
        return False

def main():
    """Main diagnosis function"""
    print("Monitoring system diagnosis")
    print("=" * 60)
    
    # 1. Check Django metrics
    django_ok, django_metrics = check_django_metrics()
    
    # 2. Check Prometheus targets
    prometheus_targets_ok, django_target = check_prometheus_targets()
    
    # 3. Check metrics in Prometheus
    prometheus_metrics_ok, prometheus_metrics = check_prometheus_metrics()
    
    # 4. Check Grafana
    grafana_ok, prometheus_ds = check_grafana_connection()
    
    # 5. Generate test data
    if django_ok:
        generate_test_data()
    
    # Results
    print("\n" + "=" * 60)
    print("Diagnosis results:")
    print(f"Django metrics: {'OK' if django_ok else 'ERROR'}")
    print(f"Prometheus targets: {'OK' if prometheus_targets_ok else 'ERROR'}")
    print(f"Prometheus metrics: {'OK' if prometheus_metrics_ok else 'ERROR'}")
    print(f"Grafana: {'OK' if grafana_ok else 'ERROR'}")
    
    if django_ok and prometheus_targets_ok and prometheus_metrics_ok and grafana_ok:
        print("\nAll components working correctly!")
        print("\nHow to use:")
        print("1. Prometheus: http://localhost:9090")
        print("   - Status -> Targets - check data sources")
        print("   - Graph - query metrics")
        print("   - Alerts - configure alerts")
        print("\n2. Grafana: http://localhost:3000 (admin/admin)")
        print("   - Dashboards - view dashboards")
        print("   - Data Sources - configure sources")
        print("   - Explore - explore data")
    else:
        print("\nSome components need attention")
        print("\nRecommendations:")
        if not django_ok:
            print("- Check Django: http://localhost:8000/metrics")
        if not prometheus_targets_ok:
            print("- Check Prometheus configuration")
        if not prometheus_metrics_ok:
            print("- Check Django to Prometheus connection")
        if not grafana_ok:
            print("- Check Grafana: http://localhost:3000")

if __name__ == "__main__":
    main()

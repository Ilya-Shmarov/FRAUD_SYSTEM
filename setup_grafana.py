#!/usr/bin/env python
import requests
import json
import time

def setup_grafana():
    grafana_url = "http://localhost:3000"
    
    print("=== Setting up Grafana ===")
    
    # Wait for Grafana to start
    print("Waiting for Grafana to start...")
    for i in range(30):
        try:
            response = requests.get(f"{grafana_url}/api/health")
            if response.status_code == 200:
                print("Grafana is ready!")
                break
        except:
            pass
        time.sleep(2)
    else:
        print("Grafana failed to start")
        return
    
    # Login
    print("Logging in...")
    login_data = {
        "user": "admin",
        "password": "admin"
    }
    
    session = requests.Session()
    response = session.post(f"{grafana_url}/login", json=login_data)
    
    if response.status_code == 200:
        print("Login successful!")
    else:
        print("Login failed, trying default credentials...")
        # Try default admin/admin
        response = session.post(f"{grafana_url}/login", json={
            "user": "admin",
            "password": "admin"
        })
    
    # Add Prometheus data source
    print("Adding Prometheus data source...")
    datasource = {
        "name": "Prometheus",
        "type": "prometheus",
        "url": "http://prometheus:9090",
        "access": "proxy",
        "isDefault": True
    }
    
    response = session.post(f"{grafana_url}/api/datasources", json=datasource)
    if response.status_code == 200:
        print("Prometheus data source added!")
    else:
        print(f"Failed to add data source: {response.text}")
    
    print("\n=== Grafana Setup Complete ===")
    print("Access Grafana at: http://localhost:3000")
    print("Username: admin")
    print("Password: admin")

if __name__ == "__main__":
    setup_grafana()

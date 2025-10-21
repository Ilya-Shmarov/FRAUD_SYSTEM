#!/usr/bin/env python3
"""
Simple test for CSV export functionality
"""
import requests
import json

def test_export_page():
    """Test export page accessibility"""
    print("Testing export page...")
    
    base_url = "http://localhost:8000"
    
    try:
        response = requests.get(f"{base_url}/export/", timeout=10)
        if response.status_code == 200:
            print("OK: Export page accessible")
            if "Data Export" in response.text:
                print("OK: Page content correct")
            else:
                print("WARNING: Page content missing expected text")
        else:
            print(f"ERROR: Export page failed - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Export page error - {e}")

def test_csv_export_api():
    """Test CSV export via API"""
    print("\nTesting CSV export API...")
    
    base_url = "http://localhost:8000"
    
    # Test transactions export
    print("1. Testing transactions export...")
    try:
        response = requests.get(f"{base_url}/api/export/transactions", timeout=10)
        if response.status_code == 200:
            print("OK: Transactions CSV export working")
            print(f"   Content-Type: {response.headers.get('Content-Type')}")
            print(f"   Content-Length: {len(response.content)} bytes")
        else:
            print(f"ERROR: Transactions CSV export failed - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Transactions CSV export error - {e}")
    
    # Test fraud-only export
    print("2. Testing fraud-only export...")
    try:
        response = requests.get(f"{base_url}/api/export/transactions?fraud_only=true", timeout=10)
        if response.status_code == 200:
            print("OK: Fraud-only CSV export working")
            print(f"   Content-Length: {len(response.content)} bytes")
        else:
            print(f"ERROR: Fraud-only CSV export failed - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Fraud-only CSV export error - {e}")
    
    # Test JSON export
    print("3. Testing JSON export...")
    try:
        response = requests.get(f"{base_url}/api/export/transactions?format=json", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("OK: JSON export working")
            print(f"   Records: {data.get('count', 0)}")
        else:
            print(f"ERROR: JSON export failed - {response.status_code}")
    except Exception as e:
        print(f"ERROR: JSON export error - {e}")

def test_admin_access():
    """Test admin access"""
    print("\nTesting admin access...")
    
    try:
        response = requests.get("http://localhost:8000/admin/", timeout=10)
        if response.status_code == 200:
            print("OK: Django Admin accessible")
        else:
            print(f"ERROR: Django Admin - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Django Admin error - {e}")

def test_metrics():
    """Test metrics endpoint"""
    print("\nTesting metrics endpoint...")
    
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=10)
        if response.status_code == 200:
            print("OK: Metrics endpoint working")
            content = response.text
            if "fraud_detection_transactions_total" in content:
                print("OK: Fraud detection metrics found")
            else:
                print("WARNING: Fraud detection metrics not found")
        else:
            print(f"ERROR: Metrics endpoint - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Metrics endpoint error - {e}")

def main():
    """Main function"""
    print("CSV Export Testing")
    print("=" * 50)
    
    # Test export page
    test_export_page()
    
    # Test CSV export API
    test_csv_export_api()
    
    # Test admin access
    test_admin_access()
    
    # Test metrics
    test_metrics()
    
    print("\nCSV export testing completed!")
    print("\nNext steps:")
    print("• Check export page: http://localhost:8000/export/")
    print("• Check Django Admin: http://localhost:8000/admin/")
    print("• Test CSV downloads from admin interface")
    print("• Configure email settings for notifications")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Test CSV export functionality
"""
import os
import sys
import django
from pathlib import Path
import requests
import json

# Add project path
sys.path.append(str(Path(__file__).parent))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction
from app.notifications.models import Notification
from app.rules.models import Rule

def test_csv_export_api():
    """Test CSV export via API"""
    print("Testing CSV export API...")
    
    base_url = "http://localhost:8000"
    
    # Test transactions export
    print("1. Testing transactions export...")
    try:
        response = requests.get(f"{base_url}/api/export/transactions", timeout=10)
        if response.status_code == 200:
            print("✅ Transactions CSV export: OK")
            print(f"   Content-Type: {response.headers.get('Content-Type')}")
            print(f"   Content-Length: {len(response.content)} bytes")
        else:
            print(f"❌ Transactions CSV export failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Transactions CSV export error: {e}")
    
    # Test fraud-only export
    print("2. Testing fraud-only export...")
    try:
        response = requests.get(f"{base_url}/api/export/transactions?fraud_only=true", timeout=10)
        if response.status_code == 200:
            print("✅ Fraud-only CSV export: OK")
            print(f"   Content-Length: {len(response.content)} bytes")
        else:
            print(f"❌ Fraud-only CSV export failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Fraud-only CSV export error: {e}")
    
    # Test JSON export
    print("3. Testing JSON export...")
    try:
        response = requests.get(f"{base_url}/api/export/transactions?format=json", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ JSON export: OK")
            print(f"   Records: {data.get('count', 0)}")
        else:
            print(f"❌ JSON export failed: {response.status_code}")
    except Exception as e:
        print(f"❌ JSON export error: {e}")

def test_export_page():
    """Test export page accessibility"""
    print("\nTesting export page...")
    
    base_url = "http://localhost:8000"
    
    try:
        response = requests.get(f"{base_url}/export/", timeout=10)
        if response.status_code == 200:
            print("✅ Export page: OK")
            if "Data Export" in response.text:
                print("   Page content: OK")
            else:
                print("   Page content: Missing expected content")
        else:
            print(f"❌ Export page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Export page error: {e}")

def test_database_stats():
    """Test database statistics"""
    print("\nDatabase statistics:")
    
    try:
        total_transactions = Transaction.objects.count()
        fraud_transactions = Transaction.objects.filter(is_fraud=True).count()
        notifications = Notification.objects.count()
        rules = Rule.objects.count()
        
        print(f"Total transactions: {total_transactions}")
        print(f"Fraud transactions: {fraud_transactions}")
        print(f"Notifications: {notifications}")
        print(f"Rules: {rules}")
        
        if total_transactions > 0:
            fraud_rate = (fraud_transactions / total_transactions) * 100
            print(f"Fraud rate: {fraud_rate:.1f}%")
        
    except Exception as e:
        print(f"❌ Database stats error: {e}")

def test_admin_export():
    """Test admin export functionality"""
    print("\nTesting admin export functionality...")
    
    try:
        # Test if we can access admin
        response = requests.get("http://localhost:8000/admin/", timeout=10)
        if response.status_code == 200:
            print("✅ Django Admin: Accessible")
        else:
            print(f"❌ Django Admin: {response.status_code}")
    except Exception as e:
        print(f"❌ Django Admin error: {e}")

def main():
    """Main function"""
    print("CSV Export Testing")
    print("=" * 50)
    
    # Test database stats
    test_database_stats()
    
    # Test export page
    test_export_page()
    
    # Test CSV export API
    test_csv_export_api()
    
    # Test admin export
    test_admin_export()
    
    print("\nCSV export testing completed!")
    print("\nNext steps:")
    print("• Check export page: http://localhost:8000/export/")
    print("• Check Django Admin: http://localhost:8000/admin/")
    print("• Test CSV downloads from admin interface")
    print("• Check email notifications if configured")

if __name__ == "__main__":
    main()

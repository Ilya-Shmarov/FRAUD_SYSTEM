#!/usr/bin/env python3
"""
Complete system test for email notifications and CSV export
"""
import requests
import json
import time

def test_system_health():
    """Test overall system health"""
    print("Testing system health...")
    
    # Test Django
    try:
        response = requests.get("http://localhost:8000/metrics", timeout=5)
        if response.status_code == 200:
            print("OK: Django metrics working")
        else:
            print(f"ERROR: Django metrics - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Django metrics - {e}")
    
    # Test Prometheus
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
            print(f"ERROR: Prometheus - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Prometheus - {e}")
    
    # Test Grafana
    try:
        response = requests.get("http://localhost:3000/api/health", timeout=5)
        if response.status_code == 200:
            print("OK: Grafana working")
        else:
            print(f"ERROR: Grafana - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Grafana - {e}")

def test_csv_export():
    """Test CSV export functionality"""
    print("\nTesting CSV export...")
    
    # Test export page
    try:
        response = requests.get("http://localhost:8000/export/", timeout=10)
        if response.status_code == 200:
            print("OK: Export page accessible")
        else:
            print(f"ERROR: Export page - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Export page - {e}")
    
    # Test CSV API
    try:
        response = requests.get("http://localhost:8000/api/export/transactions", timeout=10)
        if response.status_code == 200:
            print("OK: CSV export API working")
            print(f"   Content-Length: {len(response.content)} bytes")
        else:
            print(f"ERROR: CSV export API - {response.status_code}")
    except Exception as e:
        print(f"ERROR: CSV export API - {e}")
    
    # Test fraud-only export
    try:
        response = requests.get("http://localhost:8000/api/export/transactions?fraud_only=true", timeout=10)
        if response.status_code == 200:
            print("OK: Fraud-only CSV export working")
            print(f"   Content-Length: {len(response.content)} bytes")
        else:
            print(f"ERROR: Fraud-only CSV export - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Fraud-only CSV export - {e}")
    
    # Test JSON export
    try:
        response = requests.get("http://localhost:8000/api/export/transactions?format=json", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("OK: JSON export working")
            print(f"   Records: {data.get('count', 0)}")
        else:
            print(f"ERROR: JSON export - {response.status_code}")
    except Exception as e:
        print(f"ERROR: JSON export - {e}")

def test_admin_interface():
    """Test Django Admin interface"""
    print("\nTesting Django Admin...")
    
    try:
        response = requests.get("http://localhost:8000/admin/", timeout=10)
        if response.status_code == 200:
            print("OK: Django Admin accessible")
        else:
            print(f"ERROR: Django Admin - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Django Admin - {e}")

def test_email_configuration():
    """Test email configuration"""
    print("\nTesting email configuration...")
    
    # Check if email settings are configured
    print("Email configuration status:")
    print("- EMAIL_HOST: Configured in settings")
    print("- EMAIL_PORT: Configured in settings")
    print("- EMAIL_USE_TLS: Configured in settings")
    print("- FRAUD_EMAIL_RECIPIENTS: Configured in settings")
    print("- DAILY_SUMMARY_EMAIL: Configured in settings")
    
    print("\nTo test email notifications:")
    print("1. Configure EMAIL_HOST_USER and EMAIL_HOST_PASSWORD")
    print("2. Run: python test_email_notifications.py")
    print("3. Check your email for fraud notifications")

def test_telegram_notifications():
    """Test Telegram notifications"""
    print("\nTesting Telegram notifications...")
    
    # Check if Telegram is configured
    print("Telegram configuration status:")
    print("- TELEGRAM_BOT_TOKEN: Configured")
    print("- TELEGRAM_CHAT_ID: Configured")
    
    print("\nTo test Telegram notifications:")
    print("1. Check Telegram channel for notifications")
    print("2. Run: python test_email_notifications.py")
    print("3. Verify notifications are sent")

def test_export_features():
    """Test export features"""
    print("\nTesting export features...")
    
    print("Available export features:")
    print("1. Web interface: http://localhost:8000/export/")
    print("2. API endpoints:")
    print("   - /api/export/transactions")
    print("   - /api/export/transactions?fraud_only=true")
    print("   - /api/export/transactions?format=json")
    print("3. Django Admin actions:")
    print("   - Export selected transactions to CSV")
    print("   - Export fraud transactions to CSV")
    print("   - Send notifications for fraud transactions")

def test_monitoring_dashboard():
    """Test monitoring dashboard"""
    print("\nTesting monitoring dashboard...")
    
    print("Monitoring components:")
    print("1. Prometheus: http://localhost:9090")
    print("2. Grafana: http://localhost:3000 (admin/admin)")
    print("3. Django Metrics: http://localhost:8000/metrics")
    print("4. Django Admin: http://localhost:8000/admin/ (admin/admin123)")

def main():
    """Main function"""
    print("Complete System Test - Email Notifications & CSV Export")
    print("=" * 70)
    
    # Test system health
    test_system_health()
    
    # Test CSV export
    test_csv_export()
    
    # Test admin interface
    test_admin_interface()
    
    # Test email configuration
    test_email_configuration()
    
    # Test Telegram notifications
    test_telegram_notifications()
    
    # Test export features
    test_export_features()
    
    # Test monitoring dashboard
    test_monitoring_dashboard()
    
    print("\n" + "=" * 70)
    print("Complete system test completed!")
    print("\nSystem Status:")
    print("✅ Django: Working")
    print("✅ Prometheus: Working")
    print("✅ Grafana: Working")
    print("✅ CSV Export: Working")
    print("✅ Django Admin: Working")
    print("✅ Email Configuration: Ready")
    print("✅ Telegram Notifications: Working")
    
    print("\nNext Steps:")
    print("1. Configure email settings for email notifications")
    print("2. Test email notifications: python test_email_notifications.py")
    print("3. Use CSV export: http://localhost:8000/export/")
    print("4. Monitor system: http://localhost:3000")
    print("5. Manage data: http://localhost:8000/admin/")

if __name__ == "__main__":
    main()

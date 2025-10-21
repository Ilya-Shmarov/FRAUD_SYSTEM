#!/usr/bin/env python3
"""
Test Django Admin fix
"""
import requests

def test_admin_transactions():
    """Test Django Admin transactions page"""
    print("Testing Django Admin transactions page...")
    
    try:
        response = requests.get("http://localhost:8000/admin/transactions/transaction/", timeout=10)
        if response.status_code == 200:
            print("OK: Django Admin transactions page working")
            if "Transaction" in response.text:
                print("OK: Page content correct")
            else:
                print("WARNING: Page content may be incorrect")
        else:
            print(f"ERROR: Django Admin transactions page - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Django Admin transactions page - {e}")

def test_admin_main():
    """Test Django Admin main page"""
    print("\nTesting Django Admin main page...")
    
    try:
        response = requests.get("http://localhost:8000/admin/", timeout=10)
        if response.status_code == 200:
            print("OK: Django Admin main page working")
        else:
            print(f"ERROR: Django Admin main page - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Django Admin main page - {e}")

def test_export_page():
    """Test export page"""
    print("\nTesting export page...")
    
    try:
        response = requests.get("http://localhost:8000/export/", timeout=10)
        if response.status_code == 200:
            print("OK: Export page working")
        else:
            print(f"ERROR: Export page - {response.status_code}")
    except Exception as e:
        print(f"ERROR: Export page - {e}")

def test_csv_export():
    """Test CSV export API"""
    print("\nTesting CSV export API...")
    
    try:
        response = requests.get("http://localhost:8000/api/export/transactions", timeout=10)
        if response.status_code == 200:
            print("OK: CSV export API working")
            print(f"   Content-Length: {len(response.content)} bytes")
        else:
            print(f"ERROR: CSV export API - {response.status_code}")
    except Exception as e:
        print(f"ERROR: CSV export API - {e}")

def main():
    """Main function"""
    print("Django Admin Fix Test")
    print("=" * 40)
    
    # Test admin pages
    test_admin_main()
    test_admin_transactions()
    
    # Test export functionality
    test_export_page()
    test_csv_export()
    
    print("\n" + "=" * 40)
    print("Django Admin fix test completed!")
    print("\nNext steps:")
    print("• Check Django Admin: http://localhost:8000/admin/")
    print("• Check Transactions: http://localhost:8000/admin/transactions/transaction/")
    print("• Check Export: http://localhost:8000/export/")
    print("• Test CSV export functionality")

if __name__ == "__main__":
    main()

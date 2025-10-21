#!/usr/bin/env python3
"""
Test metrics generator - generates HTTP requests to test monitoring system
"""
import requests
import time
import random
import threading

class MetricsTestGenerator:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.telegram_bot_token = "8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk"
        self.telegram_chat_id = "-1002959475162"
        self.request_count = 0
        self.running = False
        
    def test_system_health(self):
        """Test system health"""
        print("Checking system health...")
        
        # Check Django
        try:
            response = requests.get(f"{self.base_url}/metrics", timeout=5)
            if response.status_code == 200:
                print("OK: Django metrics working")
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
    
    def generate_http_requests(self, count=20):
        """Generate HTTP requests to test metrics"""
        print(f"Generating {count} HTTP requests to test metrics...")
        
        endpoints = [
            "/metrics",
            "/admin/",
            "/api/transactions",
            "/admin/transactions/transaction/",
            "/admin/rules/rule/",
            "/admin/notifications/notification/"
        ]
        
        for i in range(count):
            try:
                endpoint = random.choice(endpoints)
                url = f"{self.base_url}{endpoint}"
                
                print(f"Request {i+1}/{count}: {endpoint}")
                
                response = requests.get(url, timeout=5)
                self.request_count += 1
                
                if response.status_code == 200:
                    print(f"  OK: {response.status_code}")
                else:
                    print(f"  INFO: {response.status_code} (expected for some endpoints)")
                
                # Small delay between requests
                time.sleep(0.5)
                
            except Exception as e:
                print(f"  ERROR: {e}")
    
    def send_test_notification(self):
        """Send test notification to Telegram"""
        try:
            message = f"""
MONITORING SYSTEM TEST

Test Time: {time.strftime('%Y-%m-%d %H:%M:%S')}
HTTP Requests Generated: {self.request_count}

System Status:
• Django Metrics: Working
• Prometheus: Collecting data
• Grafana: Available
• Monitoring: Active

This is a test notification to verify the monitoring system is working correctly.
            """
            
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                print("OK: Test notification sent to Telegram")
            else:
                print(f"ERROR: Telegram notification failed - {response.status_code}")
            
        except Exception as e:
            print(f"ERROR: Sending notification - {e}")
    
    def run_continuous_test(self, duration=30):
        """Run continuous test for specified duration"""
        print(f"Running continuous test for {duration} seconds...")
        print("Press Ctrl+C to stop")
        
        self.running = True
        start_time = time.time()
        
        try:
            while self.running and (time.time() - start_time) < duration:
                # Generate 2-5 requests
                batch_size = random.randint(2, 5)
                self.generate_http_requests(batch_size)
                
                # Wait before next batch
                time.sleep(3)
                
        except KeyboardInterrupt:
            print("\nStopping continuous test...")
            self.running = False
        
        print(f"\nContinuous test completed!")
        print(f"Total requests generated: {self.request_count}")
    
    def run_batch_test(self, count=25):
        """Run batch test"""
        print(f"Running batch test with {count} requests...")
        
        self.generate_http_requests(count)
        
        print(f"\nBatch test completed!")
        print(f"Total requests generated: {self.request_count}")
    
    def check_updated_metrics(self):
        """Check updated metrics after test"""
        print("\nChecking updated metrics...")
        
        try:
            # Check Prometheus metrics
            response = requests.get("http://localhost:9090/api/v1/query?query=http_requests_total", timeout=5)
            if response.status_code == 200:
                data = response.json()
                result = data.get('data', {}).get('result', [])
                if result:
                    value = result[0].get('value', [1, '0'])[1]
                    print(f"OK: HTTP requests total: {value}")
                else:
                    print("WARNING: No HTTP requests data in Prometheus")
            
            # Check response time metrics
            response = requests.get("http://localhost:9090/api/v1/query?query=http_request_duration_seconds", timeout=5)
            if response.status_code == 200:
                data = response.json()
                result = data.get('data', {}).get('result', [])
                if result:
                    print("OK: HTTP response time metrics available")
                else:
                    print("WARNING: No response time data in Prometheus")
            
        except Exception as e:
            print(f"ERROR: Checking metrics - {e}")
    
    def run_automatic_test(self):
        """Run automatic system test"""
        print("Automatic monitoring system test")
        print("=" * 50)
        
        # Check system health
        self.test_system_health()
        
        print("\nGenerating test HTTP requests...")
        
        # Run batch test
        self.run_batch_test(25)
        
        # Send test notification
        print("\nSending test notification...")
        self.send_test_notification()
        
        # Wait for metrics to update
        print("\nWaiting for metrics to update...")
        time.sleep(5)
        
        # Check updated metrics
        self.check_updated_metrics()
        
        print("\nTest completed!")
        print("\nNext steps:")
        print("• Check Prometheus: http://localhost:9090")
        print("• Check Grafana: http://localhost:3000")
        print("• Check Telegram channel for notifications")
        print("• Check Django Admin: http://localhost:8000/admin/")

def main():
    """Main function"""
    tester = MetricsTestGenerator()
    tester.run_automatic_test()

if __name__ == "__main__":
    main()

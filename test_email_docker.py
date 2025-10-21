#!/usr/bin/env python3
"""
Test email notifications via Docker exec
"""
import subprocess
import json

def run_docker_command(command):
    """Run command in Docker container"""
    try:
        result = subprocess.run(
            f"docker-compose exec -T web {command}",
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)

def test_email_via_docker():
    """Test email notifications via Docker"""
    print("Testing Email Notifications via Docker")
    print("=" * 50)
    print("From: hakatonovh@gmail.com")
    print("To: ilya.shmarov13@mail.ru")
    print("=" * 50)
    
    # Test 1: Create test transaction
    print("Creating test fraud transaction...")
    success, stdout, stderr = run_docker_command("python create_test_transaction.py")
    if success:
        print("OK: Test transaction created")
        print(stdout)
    else:
        print("ERROR: Failed to create transaction")
        print(stderr)
        return
    
    # Test 2: Send notifications
    print("\nSending notifications...")
    success, stdout, stderr = run_docker_command("python send_test_notifications.py")
    if success:
        print("OK: Notifications sent")
        print(stdout)
    else:
        print("ERROR: Failed to send notifications")
        print(stderr)

def main():
    """Main function"""
    print("Email Notification Test via Docker")
    print("=" * 50)
    
    # Check if containers are running
    print("Checking Docker containers...")
    success, stdout, stderr = run_docker_command("echo 'Docker connection test'")
    if not success:
        print("ERROR: Cannot connect to Docker containers")
        print("Make sure to run: docker-compose up -d")
        return
    
    print("OK: Docker containers are running")
    
    # Run email tests
    test_email_via_docker()
    
    print("\n" + "=" * 50)
    print("Email notification test completed!")
    print("\nCheck your email: ilya.shmarov13@mail.ru")
    print("Check Telegram channel for notifications")

if __name__ == "__main__":
    main()

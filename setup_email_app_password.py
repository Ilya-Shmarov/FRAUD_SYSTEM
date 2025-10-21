#!/usr/bin/env python3
"""
Setup email with Gmail App Password
"""
import os
import subprocess

def setup_email_app_password():
    """Setup email with Gmail App Password"""
    print("Gmail App Password Setup")
    print("=" * 40)
    print()
    print("Gmail requires App Password instead of regular password.")
    print("Follow these steps:")
    print()
    print("1. Go to: https://myaccount.google.com/")
    print("2. Security > 2-Step Verification (enable if not enabled)")
    print("3. Security > App passwords")
    print("4. Create new app password for 'Mail'")
    print("5. Copy the 16-character password")
    print()
    
    app_password = input("Enter your Gmail App Password (16 characters): ").strip()
    
    if len(app_password) != 16:
        print("ERROR: App Password should be 16 characters long")
        return
    
    # Update docker-compose.yml
    print("\nUpdating docker-compose.yml...")
    
    # Read current file
    with open('docker-compose.yml', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace the password
    content = content.replace(
        'EMAIL_HOST_PASSWORD=${GMAIL_APP_PASSWORD:-Zxasqw102030}',
        f'EMAIL_HOST_PASSWORD={app_password}'
    )
    
    # Write back
    with open('docker-compose.yml', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ docker-compose.yml updated")
    
    # Restart containers
    print("\nRestarting Docker containers...")
    try:
        subprocess.run("docker-compose down", shell=True, check=True)
        subprocess.run("docker-compose up -d", shell=True, check=True)
        print("✅ Containers restarted")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error restarting containers: {e}")
        return
    
    # Test email
    print("\nTesting email...")
    try:
        result = subprocess.run("python test_email_docker.py", shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Email test successful!")
            print("Check your email: ilya.shmarov13@mail.ru")
        else:
            print("❌ Email test failed")
            print(result.stderr)
    except Exception as e:
        print(f"❌ Error testing email: {e}")

if __name__ == "__main__":
    setup_email_app_password()

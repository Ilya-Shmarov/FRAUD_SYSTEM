#!/usr/bin/env python3
"""
Setup email configuration for fraud detection system
"""
import os
import sys
import django
from pathlib import Path

# Add project path
sys.path.append(str(Path(__file__).parent))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

def setup_email_config():
    """Setup email configuration"""
    print("Email Configuration Setup")
    print("=" * 50)
    
    print("\n1. Gmail Configuration (Recommended):")
    print("   EMAIL_HOST = 'smtp.gmail.com'")
    print("   EMAIL_PORT = 587")
    print("   EMAIL_USE_TLS = True")
    print("   EMAIL_HOST_USER = 'your-email@gmail.com'")
    print("   EMAIL_HOST_PASSWORD = 'your-app-password'")
    print("   DEFAULT_FROM_EMAIL = 'your-email@gmail.com'")
    
    print("\n2. Outlook Configuration:")
    print("   EMAIL_HOST = 'smtp-mail.outlook.com'")
    print("   EMAIL_PORT = 587")
    print("   EMAIL_USE_TLS = True")
    print("   EMAIL_HOST_USER = 'your-email@outlook.com'")
    print("   EMAIL_HOST_PASSWORD = 'your-password'")
    print("   DEFAULT_FROM_EMAIL = 'your-email@outlook.com'")
    
    print("\n3. Custom SMTP Configuration:")
    print("   EMAIL_HOST = 'your-smtp-server.com'")
    print("   EMAIL_PORT = 587")
    print("   EMAIL_USE_TLS = True")
    print("   EMAIL_HOST_USER = 'your-username'")
    print("   EMAIL_HOST_PASSWORD = 'your-password'")
    print("   DEFAULT_FROM_EMAIL = 'noreply@your-domain.com'")
    
    print("\n4. Environment Variables to Set:")
    print("   export EMAIL_HOST='smtp.gmail.com'")
    print("   export EMAIL_PORT='587'")
    print("   export EMAIL_USE_TLS='True'")
    print("   export EMAIL_HOST_USER='your-email@gmail.com'")
    print("   export EMAIL_HOST_PASSWORD='your-app-password'")
    print("   export DEFAULT_FROM_EMAIL='your-email@gmail.com'")
    print("   export FRAUD_EMAIL_RECIPIENTS='admin@example.com,security@example.com'")
    print("   export DAILY_SUMMARY_EMAIL='admin@example.com'")
    
    print("\n5. Docker Compose Environment Variables:")
    print("   Add to docker-compose.yml:")
    print("   environment:")
    print("     - EMAIL_HOST=smtp.gmail.com")
    print("     - EMAIL_PORT=587")
    print("     - EMAIL_USE_TLS=True")
    print("     - EMAIL_HOST_USER=your-email@gmail.com")
    print("     - EMAIL_HOST_PASSWORD=your-app-password")
    print("     - DEFAULT_FROM_EMAIL=your-email@gmail.com")
    print("     - FRAUD_EMAIL_RECIPIENTS=admin@example.com,security@example.com")
    print("     - DAILY_SUMMARY_EMAIL=admin@example.com")
    
    print("\n6. Gmail App Password Setup:")
    print("   1. Enable 2-Factor Authentication in Gmail")
    print("   2. Go to Google Account Settings")
    print("   3. Security > 2-Step Verification > App passwords")
    print("   4. Generate app password for 'Mail'")
    print("   5. Use this password as EMAIL_HOST_PASSWORD")
    
    print("\n7. Testing Email Configuration:")
    print("   Run: python test_email_notifications.py")
    
    print("\n8. Email Templates Available:")
    print("   - Fraud alert emails (HTML + Text)")
    print("   - Daily summary emails")
    print("   - Custom notification templates")
    
    print("\nSetup completed!")
    print("\nNext steps:")
    print("1. Configure your email settings")
    print("2. Set environment variables")
    print("3. Restart Docker containers")
    print("4. Test email notifications")

def create_sample_env_file():
    """Create sample .env file"""
    env_content = """
# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=your-email@gmail.com

# Email Recipients
FRAUD_EMAIL_RECIPIENTS=admin@example.com,security@example.com
DAILY_SUMMARY_EMAIL=admin@example.com

# Telegram Configuration (existing)
TELEGRAM_BOT_TOKEN=8116824384:AAEHdlP4VSpP75WMxXbwtfCd0x9mlpV2Oxk
TELEGRAM_CHAT_ID=-1002959475162
"""
    
    with open('.env.sample', 'w') as f:
        f.write(env_content)
    
    print("\nCreated .env.sample file with email configuration template")

def main():
    """Main function"""
    setup_email_config()
    create_sample_env_file()

if __name__ == "__main__":
    main()

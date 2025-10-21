#!/usr/bin/env python3
"""
Test email notifications for fraud detection system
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

from app.transactions.models import Transaction
from app.notifications.notification_sender import UniversalNotificationSender
import random
import uuid
from datetime import datetime, timedelta

def create_test_fraud_transaction():
    """Create a test fraud transaction"""
    transaction = Transaction.objects.create(
        correlation_id=str(uuid.uuid4()),
        amount=random.choice([150000, 200000, 300000, 500000]),
        from_account=random.choice(['SUSPICIOUS_001', 'FRAUD_USER_002', 'BLACKLISTED_003']),
        to_account=f"MERCHANT_{random.randint(100000, 999999)}",
        transaction_type="transfer",
        timestamp=datetime.now() - timedelta(minutes=random.randint(1, 60)),
        is_fraud=True,
        fraud_score=random.uniform(0.8, 0.95),
        status='processed'
    )
    return transaction

def test_email_notifications():
    """Test email notification system"""
    print("Testing email notification system...")
    
    # Create test fraud transaction
    print("Creating test fraud transaction...")
    transaction = create_test_fraud_transaction()
    print(f"Created transaction: {transaction.correlation_id}")
    
    # Test notification sender
    print("Sending notifications...")
    sender = UniversalNotificationSender()
    
    # Send notifications (both email and telegram)
    notifications_sent = sender.send_fraud_notification(transaction)
    print(f"Notifications sent via: {', '.join(notifications_sent)}")
    
    # Check notification records
    from app.notifications.models import Notification
    notifications = Notification.objects.filter(transaction=transaction)
    print(f"Notification records created: {notifications.count()}")
    
    for notification in notifications:
        print(f"  - {notification.channel} to {notification.recipient}: {notification.status}")
    
    print("Email notification test completed!")
    return transaction

def test_daily_summary():
    """Test daily summary email"""
    print("\nTesting daily summary email...")
    
    sender = UniversalNotificationSender()
    sender.send_daily_summary()
    
    print("Daily summary email test completed!")

def main():
    """Main function"""
    print("Email notification testing")
    print("=" * 50)
    
    try:
        # Test individual fraud notification
        transaction = test_email_notifications()
        
        # Test daily summary
        test_daily_summary()
        
        print("\nAll email notification tests completed!")
        print("\nNext steps:")
        print("• Check your email for fraud notifications")
        print("• Check Telegram channel for notifications")
        print("• Check Django Admin: http://localhost:8000/admin/")
        print("• Check Notifications section in admin")
        
    except Exception as e:
        print(f"Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

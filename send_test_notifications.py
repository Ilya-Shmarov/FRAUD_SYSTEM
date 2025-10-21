#!/usr/bin/env python3
"""
Send test notifications for email testing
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

def send_test_notifications():
    """Send test notifications"""
    print("Sending test notifications...")
    
    # Get the latest fraud transaction
    transaction = Transaction.objects.filter(is_fraud=True).last()
    if not transaction:
        print("No fraud transactions found")
        return
    
    print("Sending notifications for transaction: " + str(transaction.correlation_id))
    
    # Send notifications
    sender = UniversalNotificationSender()
    notifications_sent = sender.send_fraud_notification(transaction)
    print("Notifications sent via: " + ", ".join(notifications_sent))
    
    # Check notification records
    from app.notifications.models import Notification
    notifications = Notification.objects.filter(transaction=transaction)
    print("Notification records created: " + str(notifications.count()))
    
    for notification in notifications:
        print("  - " + notification.channel + " to " + notification.recipient + ": " + notification.status)

def send_daily_summary():
    """Send daily summary"""
    print("Sending daily summary...")
    
    sender = UniversalNotificationSender()
    sender.send_daily_summary()
    print("Daily summary sent")

if __name__ == "__main__":
    send_test_notifications()
    print()
    send_daily_summary()

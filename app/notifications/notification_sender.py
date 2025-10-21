#!/usr/bin/env python3
"""
Universal notification sender for fraud detection system
"""
import requests
import logging
from django.conf import settings
from .email_sender import EmailNotificationSender
from .models import Notification

logger = logging.getLogger(__name__)

class UniversalNotificationSender:
    def __init__(self):
        self.telegram_bot_token = settings.TELEGRAM_BOT_TOKEN
        self.telegram_chat_id = settings.TELEGRAM_CHAT_ID
        self.email_sender = EmailNotificationSender()
        self.fraud_email_recipients = settings.FRAUD_EMAIL_RECIPIENTS
        
    def send_fraud_notification(self, transaction):
        """Send fraud notification via all channels"""
        notifications_sent = []
        
        # Send Telegram notification
        if self.telegram_bot_token and self.telegram_chat_id:
            telegram_success = self._send_telegram_notification(transaction)
            if telegram_success:
                notifications_sent.append('telegram')
                self._create_notification_record(transaction, 'telegram', self.telegram_chat_id)
        
        # Send Email notifications
        for email in self.fraud_email_recipients:
            if email.strip():
                email_success = self.email_sender.send_fraud_notification(transaction, email.strip())
                if email_success:
                    notifications_sent.append('email')
                    self._create_notification_record(transaction, 'email', email.strip())
        
        logger.info(f"Fraud notifications sent via: {', '.join(notifications_sent)} for transaction {transaction.correlation_id}")
        return notifications_sent
    
    def _send_telegram_notification(self, transaction):
        """Send Telegram notification"""
        try:
            message = f"""
🚨 FRAUD ALERT 🚨

Transaction ID: {transaction.correlation_id}
Amount: ${transaction.amount:,.2f}
From: {transaction.from_account}
To: {transaction.to_account}
Type: {transaction.transaction_type}
Fraud Score: {transaction.fraud_score:.2f}
Time: {transaction.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

⚠️ WARNING: This transaction has been flagged as FRAUD!
            """
            
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                logger.info(f"Telegram notification sent for transaction {transaction.correlation_id}")
                return True
            else:
                logger.error(f"Telegram notification failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending Telegram notification: {e}")
            return False
    
    def _create_notification_record(self, transaction, channel, recipient):
        """Create notification record in database"""
        try:
            message = f"Transaction {transaction.correlation_id} - FRAUD"
            if channel == 'email':
                message = f"Email alert sent for transaction {transaction.correlation_id} - FRAUD"
            elif channel == 'telegram':
                message = f"Telegram alert sent for transaction {transaction.correlation_id} - FRAUD"
            
            Notification.objects.create(
                transaction=transaction,
                channel=channel,
                recipient=recipient,
                message=message,
                status='sent'
            )
            logger.info(f"Notification record created for {channel} to {recipient}")
            return True
        except Exception as e:
            logger.error(f"Error creating notification record: {e}")
            return False
    
    def send_daily_summary(self):
        """Send daily fraud summary to all channels"""
        from app.transactions.models import Transaction
        from datetime import datetime, timedelta
        
        # Get yesterday's data
        yesterday = datetime.now().date() - timedelta(days=1)
        fraud_transactions = Transaction.objects.filter(
            is_fraud=True,
            timestamp__date=yesterday
        )
        total_transactions = Transaction.objects.filter(
            timestamp__date=yesterday
        ).count()
        
        fraud_count = fraud_transactions.count()
        
        # Send email summary
        if settings.DAILY_SUMMARY_EMAIL:
            self.email_sender.send_daily_summary(
                settings.DAILY_SUMMARY_EMAIL,
                fraud_count,
                total_transactions,
                fraud_transactions
            )
        
        # Send Telegram summary
        if self.telegram_bot_token and self.telegram_chat_id:
            self._send_telegram_daily_summary(fraud_count, total_transactions, fraud_transactions)
        
        logger.info(f"Daily summary sent - {fraud_count} fraud cases out of {total_transactions} total")
    
    def _send_telegram_daily_summary(self, fraud_count, total_count, fraud_transactions):
        """Send daily summary to Telegram"""
        try:
            message = f"""
📊 Daily Fraud Detection Summary

📈 Statistics:
• Total Transactions: {total_count}
• Fraud Cases: {fraud_count}
• Fraud Rate: {(fraud_count/total_count*100):.1f}%

🚨 Recent Fraud Cases:
            """
            
            for transaction in fraud_transactions[:5]:  # Show only first 5
                message += f"""
• {transaction.correlation_id}
  Amount: ${transaction.amount:,.2f}
  From: {transaction.from_account}
  Score: {transaction.fraud_score:.2f}
                """
            
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            if response.status_code == 200:
                logger.info("Telegram daily summary sent successfully")
                return True
            else:
                logger.error(f"Telegram daily summary failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending Telegram daily summary: {e}")
            return False




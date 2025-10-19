# app/notifications/sender.py
import requests
from django.conf import settings
from app.monitoring.logging import logger

class NotificationSender:
    def __init__(self):
        self.telegram_bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', '')
        self.telegram_chat_id = getattr(settings, 'TELEGRAM_CHAT_ID', '')
    
    def send_fraud_alert(self, transaction, triggered_rules):
        """Отправка уведомления о мошенничестве"""
        message = self._format_alert_message(transaction, triggered_rules)
        
        # Отправка в Telegram
        if self.telegram_bot_token and self.telegram_chat_id:
            self._send_telegram(message)
        
        # Отправка webhook
        self._send_webhook(transaction, triggered_rules)
        
        # Логирование уведомления
        logger.info("Fraud alert sent", extra={
            'transaction_id': str(transaction.id),
            'triggered_rules_count': len(triggered_rules),
            'component': 'notifications'
        })
    
    def _format_alert_message(self, transaction, triggered_rules):
        """Форматирование сообщения об alert"""
        rules_list = "\n".join([f"• {rule['rule_name']}" for rule in triggered_rules])
        
        message = f"""
🚨 ОБНАРУЖЕНА ПОДОЗРИТЕЛЬНАЯ ОПЕРАЦИЯ

💳 Транзакция: {transaction.id}
💰 Сумма: {transaction.amount} 
👤 От: {transaction.from_account}
👥 Кому: {transaction.to_account}
🕐 Время: {transaction.timestamp}

📋 Сработавшие правила:
{rules_list}

🔗 Детали: http://youradmin.com/transactions/{transaction.id}/
        """
        return message.strip()
    
    def _send_telegram(self, message):
        """Отправка уведомления в Telegram"""
        try:
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
        except Exception as e:
            logger.error("Telegram notification failed", extra={
                'error': str(e),
                'component': 'notifications'
            })
    
    def _send_webhook(self, transaction, triggered_rules):
        """Отправка webhook уведомления"""
        webhook_url = getattr(settings, 'FRAUD_WEBHOOK_URL', '')
        
        if not webhook_url:
            return
        
        try:
            payload = {
                'transaction_id': str(transaction.id),
                'correlation_id': str(transaction.correlation_id),
                'amount': float(transaction.amount),
                'from_account': transaction.from_account,
                'to_account': transaction.to_account,
                'timestamp': transaction.timestamp.isoformat(),
                'triggered_rules': triggered_rules,
                'fraud_score': transaction.fraud_score
            }
            
            response = requests.post(webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            
        except Exception as e:
            logger.error("Webhook notification failed", extra={
                'error': str(e),
                'component': 'notifications'
            })
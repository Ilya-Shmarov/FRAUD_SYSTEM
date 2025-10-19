# app/queue/worker.py
import json
import time
from django.core.management.base import BaseCommand
from django_redis import get_redis_connection
from django.utils import timezone
from app.transactions.models import Transaction
from app.rules.engine import RuleEngine
from app.notifications.sender import NotificationSender
from app.monitoring.metrics import counter, histogram
from app.monitoring.logging import logger

class Command(BaseCommand):
    help = 'Process transaction queue'
    
    def handle(self, *args, **options):
        self.rule_engine = RuleEngine()
        self.notification_sender = NotificationSender()
        self.redis_conn = get_redis_connection("default")
        
        logger.info("Transaction worker started")
        
        while True:
            try:
                # Блокирующее получение из очереди
                message = self.redis_conn.brpop('transaction_queue', timeout=30)
                
                if message:
                    _, message_data = message
                    self.process_message(json.loads(message_data))
                
                # Перезагрузка правил каждые 100 транзакций
                # Периодическая перезагрузка правил раз в 5 минут
                # (простейшая логика, можно заменить сигналами или cache invalidation)
                # Здесь оставим заглушку вызова load_rules() на каждый цикл timeout
                self.rule_engine.load_rules()
                    
            except Exception as e:
                logger.error("Worker error", extra={
                    'error': str(e),
                    'component': 'worker'
                })
                time.sleep(1)
    
    def process_message(self, message_data):
        """Обработка сообщения из очереди"""
        correlation_id = message_data.get('correlation_id')
        transaction_data = message_data.get('transaction_data')
        
        logger.info("Processing transaction", extra={
            'correlation_id': correlation_id,
            'component': 'worker'
        })
        
        try:
            # Создание транзакции в БД
            transaction = Transaction.objects.create(
                correlation_id=correlation_id,
                **transaction_data
            )
            
            # Оценка правил
            start_time = time.time()
            is_fraud, triggered_rules, fraud_score = self.rule_engine.evaluate_transaction(transaction)
            processing_time = time.time() - start_time
            
            # Обновление статуса транзакции
            transaction.is_fraud = is_fraud
            transaction.fraud_score = fraud_score
            transaction.status = 'processed'
            transaction.metadata['triggered_rules'] = triggered_rules
            transaction.metadata['processing_time'] = processing_time
            transaction.save()
            
            # Отправка уведомлений при обнаружении мошенничества
            if is_fraud:
                self.notification_sender.send_fraud_alert(transaction, triggered_rules)
                counter('transactions_fraud_detected').inc()
            
            counter('transactions_processed').inc()
            histogram('transactions_processing_time').observe(processing_time)
            
            logger.info("Transaction processed", extra={
                'correlation_id': correlation_id,
                'transaction_id': str(transaction.id),
                'is_fraud': is_fraud,
                'processing_time': processing_time,
                'component': 'worker'
            })
            
        except Exception as e:
            logger.error("Transaction processing failed", extra={
                'correlation_id': correlation_id,
                'error': str(e),
                'component': 'worker'
            })
            metrics.counter('transactions.processing_failed').inc()
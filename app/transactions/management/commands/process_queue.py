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
        rule_engine = RuleEngine()
        notification_sender = NotificationSender()
        redis_conn = get_redis_connection("default")

        logger.info("Transaction worker started", extra={'component': 'worker'})

        while True:
            try:
                message = redis_conn.brpop('transaction_queue', timeout=30)

                if not message:
                    # periodic hot-reload
                    rule_engine.load_rules()
                    continue

                _, message_data = message
                self.process_message(json.loads(message_data), rule_engine, notification_sender)

            except Exception as e:
                logger.error("Worker error", extra={'error': str(e), 'component': 'worker'})
                time.sleep(1)

    def process_message(self, message_data, rule_engine: RuleEngine, notification_sender: NotificationSender):
        correlation_id = message_data.get('correlation_id')
        transaction_data = message_data.get('transaction_data')

        logger.info("Processing transaction", extra={'correlation_id': correlation_id, 'component': 'worker'})

        # Create Transaction in DB
        transaction = Transaction.objects.create(
            correlation_id=correlation_id,
            **transaction_data
        )

        start_time = time.time()
        is_fraud, triggered_rules, fraud_score = rule_engine.evaluate_transaction(transaction)
        processing_time = time.time() - start_time

        transaction.is_fraud = is_fraud
        transaction.fraud_score = fraud_score
        transaction.status = 'processed'
        transaction.metadata['triggered_rules'] = triggered_rules
        transaction.metadata['processing_time'] = processing_time
        transaction.save()

        if is_fraud:
            notification_sender.send_fraud_alert(transaction, triggered_rules)
            counter('transactions_fraud_detected').inc()

        counter('transactions_processed').inc()
        histogram('transactions_processing_time').observe(processing_time)

        logger.info(
            "Transaction processed",
            extra={
                'correlation_id': correlation_id,
                'transaction_id': str(transaction.id),
                'is_fraud': is_fraud,
                'processing_time': processing_time,
                'component': 'worker',
            },
        )



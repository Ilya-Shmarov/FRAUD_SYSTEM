from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from django.http import HttpResponse
from app.transactions.models import Transaction
# from app.rules.models import RuleExecutionLog  # Не используется в этом файле

_COUNTERS = {}
_HISTOGRAMS = {}
_GAUGES = {}

def counter(name):
    if name not in _COUNTERS:
        _COUNTERS[name] = Counter(name, name)
    return _COUNTERS[name]

def histogram(name, buckets=None):
    if name not in _HISTOGRAMS:
        _HISTOGRAMS[name] = Histogram(name, name, buckets=buckets)
    return _HISTOGRAMS[name]

def gauge(name):
    if name not in _GAUGES:
        _GAUGES[name] = Gauge(name, name)
    return _GAUGES[name]

def update_transaction_metrics():
    """Обновление метрик транзакций"""
    # Общее количество транзакций
    total_transactions = Transaction.objects.count()
    gauge('fraud_detection_transactions_total').set(total_transactions)
    
    # Количество мошеннических транзакций
    fraud_transactions = Transaction.objects.filter(is_fraud=True).count()
    gauge('fraud_detection_fraud_transactions_total').set(fraud_transactions)
    
    # Количество обработанных транзакций
    processed_transactions = Transaction.objects.filter(status='processed').count()
    gauge('fraud_detection_processed_transactions_total').set(processed_transactions)
    
    # Количество заблокированных транзакций
    blocked_transactions = Transaction.objects.filter(status='fraud').count()
    gauge('fraud_detection_blocked_transactions_total').set(blocked_transactions)
    
    # Общая сумма транзакций
    total_amount = sum(tx.amount for tx in Transaction.objects.all())
    gauge('fraud_detection_total_amount').set(float(total_amount))
    
    # Общая сумма мошеннических транзакций
    fraud_amount = sum(tx.amount for tx in Transaction.objects.filter(is_fraud=True))
    gauge('fraud_detection_fraud_amount').set(float(fraud_amount))

def metrics_view(request):
    # Обновляем метрики перед возвратом
    update_transaction_metrics()
    return HttpResponse(generate_latest(), content_type=CONTENT_TYPE_LATEST)


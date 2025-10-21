from django.utils.deprecation import MiddlewareMixin
from app.monitoring.metrics import update_transaction_metrics, counter, histogram
import time

class MetricsMiddleware(MiddlewareMixin):
    """Middleware для автоматического сбора метрик"""
    
    def process_request(self, request):
        request._start_time = time.time()
        return None
    
    def process_response(self, request, response):
        # Обновляем метрики транзакций
        update_transaction_metrics()
        
        # Метрики HTTP запросов
        if hasattr(request, '_start_time'):
            duration = time.time() - request._start_time
            histogram('http_request_duration_seconds', buckets=[0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1.0, 2.5, 5.0, 7.5, 10.0]).observe(duration)
        
        # Счетчики HTTP запросов
        counter('http_requests_total').inc()
        counter(f'http_requests_total_by_method_{request.method.lower()}').inc()
        counter(f'http_requests_total_by_status_{response.status_code}').inc()
        
        return response

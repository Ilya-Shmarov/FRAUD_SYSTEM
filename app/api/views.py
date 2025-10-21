# app/api/views.py
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.core.cache import cache
from django_redis import get_redis_connection
from django.utils import timezone
import json
import uuid
from .serializers import TransactionSerializer
from app.monitoring.metrics import counter
from app.monitoring.logging import logger

@api_view(['POST'])
def receive_transaction(request):
    """
    REST endpoint для приема транзакций
    """
    correlation_id = request.META.get('HTTP_X_CORRELATION_ID', str(uuid.uuid4()))
    
    logger.info("Received transaction", extra={
        'correlation_id': str(correlation_id),
        'component': 'api'
    })
    
    serializer = TransactionSerializer(data=request.data)
    
    if not serializer.is_valid():
        logger.warning("Transaction validation failed", extra={
            'correlation_id': str(correlation_id),
            'errors': serializer.errors,
            'component': 'api'
        })
        counter('transactions_validation_failed').inc()
        return Response({
            'error': 'Validation failed',
            'details': serializer.errors,
            'correlation_id': str(correlation_id)
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Защита от дубликатов
    transaction_data = serializer.validated_data
    # Создаем хеш из строкового представления данных
    transaction_hash = hash(str(sorted(transaction_data.items())))
    
    if cache.get(f'transaction_{transaction_hash}'):
        logger.warning("Duplicate transaction detected", extra={
            'correlation_id': str(correlation_id),
            'component': 'api'
        })
        counter('transactions_duplicate').inc()
        return Response({
            'error': 'Duplicate transaction',
            'correlation_id': str(correlation_id)
        }, status=status.HTTP_409_CONFLICT)
    
    cache.set(f'transaction_{transaction_hash}', True, 300)  # 5 минут
    
    # Добавляем в очередь
    try:
        redis_conn = get_redis_connection("default")
        queue_message = {
            'correlation_id': str(correlation_id),
            'transaction_data': transaction_data,
            'received_at': str(timezone.now())
        }
        redis_conn.lpush('transaction_queue', json.dumps(queue_message))
        
        logger.info("Transaction queued successfully", extra={
            'correlation_id': str(correlation_id),
            'component': 'api'
        })
        counter('transactions_received').inc()
        
        return Response({
            'status': 'queued',
            'correlation_id': str(correlation_id),
            'message': 'Transaction accepted for processing'
        }, status=status.HTTP_202_ACCEPTED)
        
    except Exception as e:
        logger.error("Queue error", extra={
            'correlation_id': str(correlation_id),
            'error': str(e),
            'component': 'api'
        })
        counter('transactions_queue_error').inc()
        return Response({
            'error': 'Internal server error',
            'correlation_id': str(correlation_id)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
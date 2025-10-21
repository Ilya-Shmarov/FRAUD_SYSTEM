# app/api/views_simple.py
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
import json
import uuid
from .serializers import TransactionSerializer
from app.transactions.models import Transaction

@api_view(['POST'])
def receive_transaction_simple(request):
    """
    Упрощенный REST endpoint для приема транзакций (без Redis)
    """
    correlation_id = request.META.get('HTTP_X_CORRELATION_ID', str(uuid.uuid4()))
    
    print(f"Received transaction with correlation_id: {correlation_id}")
    
    serializer = TransactionSerializer(data=request.data)
    
    if not serializer.is_valid():
        print(f"Transaction validation failed: {serializer.errors}")
        return Response({
            'error': 'Validation failed',
            'details': serializer.errors,
            'correlation_id': str(correlation_id)
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Создаем транзакцию напрямую в базе данных
    try:
        transaction_data = serializer.validated_data
        transaction = Transaction.objects.create(
            correlation_id=correlation_id,
            amount=transaction_data['amount'],
            from_account=transaction_data['from_account'],
            to_account=transaction_data['to_account'],
            transaction_type=transaction_data['transaction_type'],
            timestamp=transaction_data['timestamp'],
            metadata=transaction_data.get('metadata', {})
        )
        
        print(f"Transaction created with ID: {transaction.id}")
        
        return Response({
            'status': 'created',
            'correlation_id': str(correlation_id),
            'transaction_id': str(transaction.id),
            'message': 'Transaction created successfully'
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        print(f"Error creating transaction: {e}")
        return Response({
            'error': 'Internal server error',
            'correlation_id': str(correlation_id)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


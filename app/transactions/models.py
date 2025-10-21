# app/transactions/models.py
from django.db import models
import uuid

class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('transfer', 'Transfer'),
        ('payment', 'Payment'),
        ('withdrawal', 'Withdrawal'),
        ('deposit', 'Deposit'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processed', 'Processed'),
        ('fraud', 'Fraud'),
        ('reviewed', 'Reviewed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    correlation_id = models.UUIDField(default=uuid.uuid4, db_index=True)
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    from_account = models.CharField(max_length=100)
    to_account = models.CharField(max_length=100)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    timestamp = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_fraud = models.BooleanField(default=False)
    fraud_score = models.FloatField(default=0.0)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'transactions'
        indexes = [
            models.Index(fields=['from_account', 'timestamp']),
            models.Index(fields=['to_account', 'timestamp']),
            models.Index(fields=['status', 'timestamp']),
        ]


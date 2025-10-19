# app/transactions/models.py
from django.db import models
from django.contrib.postgres.fields import JSONField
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

class Rule(models.Model):
    RULE_TYPES = [
        ('threshold', 'Threshold Rule'),
        ('pattern', 'Pattern Rule'),
        ('composite', 'Composite Rule'),
        ('ml', 'ML Rule'),
    ]
    
    name = models.CharField(max_length=100)
    rule_type = models.CharField(max_length=20, choices=RULE_TYPES)
    description = models.TextField()
    condition = models.JSONField()  # Rule configuration
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'rules'
        ordering = ['priority', 'created_at']

class RuleExecutionLog(models.Model):
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE)
    triggered = models.BooleanField(default=False)
    details = models.JSONField(default=dict)
    executed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'rule_execution_logs'

class Notification(models.Model):
    CHANNEL_CHOICES = [
        ('email', 'Email'),
        ('telegram', 'Telegram'),
        ('webhook', 'Webhook'),
    ]
    
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES)
    recipient = models.CharField(max_length=255)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='sent')
    
    class Meta:
        db_table = 'notifications'

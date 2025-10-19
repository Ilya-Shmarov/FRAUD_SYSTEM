# app/api/serializers.py
from rest_framework import serializers
from django.utils import timezone
import re

class TransactionSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=15, decimal_places=2, min_value=0.01)
    from_account = serializers.CharField(max_length=100)
    to_account = serializers.CharField(max_length=100)
    transaction_type = serializers.ChoiceField(choices=[
        'transfer', 'payment', 'withdrawal', 'deposit'
    ])
    timestamp = serializers.DateTimeField()
    correlation_id = serializers.UUIDField(required=False)
    metadata = serializers.JSONField(required=False, default=dict)
    
    def validate_from_account(self, value):
        if not re.match(r'^[A-Z0-9]{10,50}$', value):
            raise serializers.ValidationError("Invalid account format")
        return value
    
    def validate_to_account(self, value):
        if not re.match(r'^[A-Z0-9]{10,50}$', value):
            raise serializers.ValidationError("Invalid account format")
        return value
    
    def validate_timestamp(self, value):
        if value > timezone.now():
            raise serializers.ValidationError("Future timestamp not allowed")
        return value
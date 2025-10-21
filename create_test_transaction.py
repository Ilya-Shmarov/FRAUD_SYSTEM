#!/usr/bin/env python3
"""
Create test fraud transaction for email testing
"""
import os
import sys
import django
from pathlib import Path

# Add project path
sys.path.append(str(Path(__file__).parent))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction
import uuid
from datetime import datetime, timedelta
import random

def create_test_fraud_transaction():
    """Create a test fraud transaction"""
    print("Creating test fraud transaction...")
    
    # Create test fraud transaction
    transaction = Transaction.objects.create(
        correlation_id=str(uuid.uuid4()),
        amount=random.choice([150000, 200000, 300000]),
        from_account=random.choice(['SUSPICIOUS_001', 'FRAUD_USER_002']),
        to_account="MERCHANT_" + str(random.randint(100000, 999999)),
        transaction_type="transfer",
        timestamp=datetime.now() - timedelta(minutes=random.randint(1, 60)),
        is_fraud=True,
        fraud_score=random.uniform(0.8, 0.95),
        status='processed'
    )
    
    print("Created transaction: " + str(transaction.correlation_id))
    print("Amount: $" + str(transaction.amount))
    print("Fraud Score: " + str(transaction.fraud_score))
    
    return transaction

if __name__ == "__main__":
    create_test_fraud_transaction()

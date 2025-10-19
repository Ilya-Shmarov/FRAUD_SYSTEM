#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Transaction, Rule, RuleExecutionLog, Notification

print("=== Database Check ===")
print(f"Transactions: {Transaction.objects.count()}")
print(f"Rules: {Rule.objects.count()}")
print(f"Rule Execution Logs: {RuleExecutionLog.objects.count()}")
print(f"Notifications: {Notification.objects.count()}")

print("\n=== Recent Transactions ===")
for tx in Transaction.objects.all()[:5]:
    print(f"ID: {tx.id}, Amount: {tx.amount}, Status: {tx.status}, Fraud: {tx.is_fraud}")

print("\n=== Active Rules ===")
for rule in Rule.objects.filter(is_active=True):
    print(f"Name: {rule.name}, Type: {rule.rule_type}, Priority: {rule.priority}")

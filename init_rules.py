#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from app.transactions.models import Rule

print("=== Initializing Rules ===")

# Threshold rule
threshold_rule, created = Rule.objects.get_or_create(
    name="High Amount Threshold",
    defaults={
        'rule_type': 'threshold',
        'description': 'Detect transactions over 100,000',
        'condition': {
            'field': 'amount',
            'operator': '>',
            'value': 100000
        },
        'is_active': True,
        'priority': 1
    }
)
print(f"Threshold rule: {'created' if created else 'already exists'}")

# Pattern rule
pattern_rule, created = Rule.objects.get_or_create(
    name="Multiple Small Transactions",
    defaults={
        'rule_type': 'pattern',
        'description': 'Detect multiple small transactions in short time',
        'condition': {
            'window_minutes': 10,
            'max_transactions': 5,
            'max_amount': 1000
        },
        'is_active': True,
        'priority': 2
    }
)
print(f"Pattern rule: {'created' if created else 'already exists'}")

# Composite rule
composite_rule, created = Rule.objects.get_or_create(
    name="Night High Amount",
    defaults={
        'rule_type': 'composite',
        'description': 'High amount transactions at night',
        'condition': {
            'operator': 'AND',
            'conditions': [
                {
                    'type': 'threshold',
                    'field': 'amount',
                    'operator': '>',
                    'value': 50000
                },
                {
                    'type': 'time_based',
                    'is_night': True
                }
            ]
        },
        'is_active': True,
        'priority': 3
    }
)
print(f"Composite rule: {'created' if created else 'already exists'}")

# ML rule
ml_rule, created = Rule.objects.get_or_create(
    name="ML Fraud Detection",
    defaults={
        'rule_type': 'ml',
        'description': 'ML-based fraud detection',
        'condition': {
            'threshold': 0.7,
            'model_version': 'v1.0'
        },
        'is_active': True,
        'priority': 4
    }
)
print(f"ML rule: {'created' if created else 'already exists'}")

print("\n=== All Rules ===")
for rule in Rule.objects.all():
    print(f"- {rule.name} ({rule.rule_type}) - {'Active' if rule.is_active else 'Inactive'}")

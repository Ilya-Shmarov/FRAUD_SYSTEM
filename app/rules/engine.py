# app/rules/engine.py
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Sum, Avg
from app.transactions.models import Transaction
from app.rules.models import Rule, RuleExecutionLog
from app.monitoring.metrics import counter, histogram
from app.monitoring.logging import logger
import json
import numpy as np

class RuleEngine:
    def __init__(self):
        self.rules_cache = {}
        self.load_rules()
    
    def load_rules(self):
        """Загрузка правил из БД"""
        active_rules = Rule.objects.filter(is_active=True).order_by('priority')
        self.rules_cache = {rule.id: rule for rule in active_rules}
        logger.info("Rules loaded", extra={'count': len(self.rules_cache)})
    
    def evaluate_transaction(self, transaction):
        """Оценка транзакции по всем правилам"""
        fraud_detected = False
        triggered_rules = []
        fraud_score = 0.0
        
        for rule_id, rule in self.rules_cache.items():
            try:
                start_time = timezone.now()
                triggered, details = self.evaluate_rule(rule, transaction)
                execution_time = (timezone.now() - start_time).total_seconds()
                
                # Логируем выполнение правила
                RuleExecutionLog.objects.create(
                    transaction=transaction,
                    rule=rule,
                    triggered=triggered,
                    details=details
                )
                
                if triggered:
                    triggered_rules.append({
                        'rule_id': rule_id,
                        'rule_name': rule.name,
                        'details': details
                    })
                    fraud_detected = True
                    
                    # Обновляем метрики
                    counter(f'rules_triggered_{rule.rule_type}').inc()
                    histogram('rules_execution_time').observe(execution_time)
                    
                logger.debug("Rule evaluated", extra={
                    'transaction_id': str(transaction.id),
                    'rule_id': rule_id,
                    'triggered': triggered,
                    'execution_time': execution_time,
                    'component': 'rules'
                })
                
            except Exception as e:
                logger.error("Rule evaluation error", extra={
                    'transaction_id': str(transaction.id),
                    'rule_id': rule_id,
                    'error': str(e),
                    'component': 'rules'
                })
                counter('rules_evaluation_error').inc()
        
        return fraud_detected, triggered_rules, fraud_score
    
    def evaluate_rule(self, rule, transaction):
        """Оценка конкретного правила"""
        rule_type = rule.rule_type
        condition = rule.condition
        
        if rule_type == 'threshold':
            return self._evaluate_threshold_rule(condition, transaction)
        elif rule_type == 'pattern':
            return self._evaluate_pattern_rule(condition, transaction)
        elif rule_type == 'composite':
            return self._evaluate_composite_rule(condition, transaction)
        elif rule_type == 'ml':
            return self._evaluate_ml_rule(condition, transaction)
        else:
            return False, {'error': 'Unknown rule type'}
    
    def _evaluate_threshold_rule(self, condition, transaction):
        """Правило порога"""
        field = condition.get('field')
        operator = condition.get('operator')
        value = condition.get('value')
        
        transaction_value = getattr(transaction, field, None)
        if transaction_value is None:
            return False, {'error': f'Field {field} not found'}
        
        triggered = False
        if operator == '>':
            triggered = transaction_value > value
        elif operator == '>=':
            triggered = transaction_value >= value
        elif operator == '<':
            triggered = transaction_value < value
        elif operator == '<=':
            triggered = transaction_value <= value
        elif operator == '==':
            triggered = transaction_value == value
        elif operator == '!=':
            triggered = transaction_value != value
        
        details = {
            'field': field,
            'operator': operator,
            'threshold': value,
            'actual_value': float(transaction_value)
        }
        
        return triggered, details
    
    def _evaluate_pattern_rule(self, condition, transaction):
        """Правило паттерна"""
        window_minutes = condition.get('window_minutes', 60)
        max_transactions = condition.get('max_transactions', 5)
        max_amount = condition.get('max_amount', 1000)
        
        time_window = transaction.timestamp - timedelta(minutes=window_minutes)
        
        # Ищем серию транзакций в окне времени
        recent_transactions = Transaction.objects.filter(
            from_account=transaction.from_account,
            timestamp__gte=time_window,
            timestamp__lte=transaction.timestamp
        )
        
        transaction_count = recent_transactions.count()
        total_amount = recent_transactions.aggregate(
            total=Sum('amount')
        )['total'] or 0
        
        triggered = (transaction_count >= max_transactions and 
                    total_amount <= max_amount)
        
        details = {
            'transaction_count': transaction_count,
            'total_amount': float(total_amount),
            'window_minutes': window_minutes,
            'max_transactions': max_transactions,
            'max_amount': max_amount
        }
        
        return triggered, details
    
    def _evaluate_composite_rule(self, condition, transaction):
        """Составное правило"""
        operator = condition.get('operator')
        conditions = condition.get('conditions', [])
        
        if operator == 'AND':
            results = []
            all_details = {}
            for cond in conditions:
                triggered, details = self._evaluate_single_condition(cond, transaction)
                results.append(triggered)
                all_details[cond.get('name', 'unknown')] = details
            
            triggered = all(results)
            return triggered, all_details
            
        elif operator == 'OR':
            results = []
            all_details = {}
            for cond in conditions:
                triggered, details = self._evaluate_single_condition(cond, transaction)
                results.append(triggered)
                all_details[cond.get('name', 'unknown')] = details
            
            triggered = any(results)
            return triggered, all_details
        
        return False, {'error': 'Unsupported operator'}
    
    def _evaluate_single_condition(self, condition, transaction):
        """Оценка одиночного условия в составе правила"""
        condition_type = condition.get('type')
        
        if condition_type == 'threshold':
            return self._evaluate_threshold_rule(condition, transaction)
        elif condition_type == 'time_based':
            return self._evaluate_time_based_condition(condition, transaction)
        else:
            return False, {'error': 'Unknown condition type'}
    
    def _evaluate_time_based_condition(self, condition, transaction):
        """Временное условие (например, ночное время)"""
        hour = transaction.timestamp.hour
        is_night = hour >= 23 or hour <= 6
        
        triggered = is_night if condition.get('is_night', True) else not is_night
        
        details = {
            'hour': hour,
            'is_night': is_night
        }
        
        return triggered, details
    
    def _evaluate_ml_rule(self, condition, transaction):
        """ML правило"""
        try:
            from .ml_model import MLModel
            model = MLModel()
            
            # Подготовка признаков для ML модели
            features = self._prepare_ml_features(transaction)
            
            # Получение вероятности мошенничества
            probability = model.predict(features)
            threshold = condition.get('threshold', 0.5)
            
            triggered = probability >= threshold
            
            details = {
                'probability': float(probability),
                'threshold': float(threshold),
                'features': features
            }
            
            return triggered, details
            
        except Exception as e:
            logger.error("ML rule evaluation failed", extra={
                'error': str(e),
                'component': 'rules'
            })
            return False, {'error': f'ML evaluation failed: {str(e)}'}
    
    def _prepare_ml_features(self, transaction):
        """Подготовка признаков для ML модели"""
        # Базовые признаки
        features = {
            'amount': float(transaction.amount),
            'hour': transaction.timestamp.hour,
            'day_of_week': transaction.timestamp.weekday(),
            'is_weekend': transaction.timestamp.weekday() >= 5
        }
        
        # Исторические признаки
        time_window = transaction.timestamp - timedelta(hours=24)
        recent_tx = Transaction.objects.filter(
            from_account=transaction.from_account,
            timestamp__gte=time_window
        ).exclude(id=transaction.id)
        
        features.update({
            'tx_count_24h': recent_tx.count(),
            'total_amount_24h': float(recent_tx.aggregate(
                total=Sum('amount'))['total'] or 0),
            'avg_amount_24h': float(recent_tx.aggregate(
                avg=Avg('amount'))['avg'] or 0)
        })
        
        return features
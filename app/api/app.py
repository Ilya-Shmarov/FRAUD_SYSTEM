from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine, text
import redis
import json
import uuid
import logging
from datetime import datetime, timedelta
import time
from typing import Dict, Any, List
import requests
from dataclasses import dataclass
import threading
from concurrent.futures import ThreadPoolExecutor
import os

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "component": "%(name)s", "correlation_id": "%(correlation_id)s", "message": "%(message)s"}',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

class CorrelationFilter(logging.Filter):
    def filter(self, record):
        record.correlation_id = getattr(threading.current_thread(), 'correlation_id', 'unknown')
        return True

logger = logging.getLogger(__name__)
logger.addFilter(CorrelationFilter())

# DELETED: Flask app not used in Django-based service
# app = Flask(__name__)
# app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'mysql://app_user:app_password@localhost:3306/fraud_detection')
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# db = SQLAlchemy(app)
# redis_client = redis.Redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379/0'))

# Модели БД
class Transaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.String(36), primary_key=True)
    correlation_id = db.Column(db.String(36), unique=True, nullable=False)
    amount = db.Column(db.Numeric(15, 2), nullable=False)
    from_account = db.Column(db.String(50), nullable=False)
    to_account = db.Column(db.String(50), nullable=False)
    transaction_type = db.Column(db.Enum('transfer', 'payment', 'withdrawal', 'deposit'), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.Enum('pending', 'processed', 'fraud', 'reviewed'), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class FraudRule(db.Model):
    __tablename__ = 'fraud_rules'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    rule_type = db.Column(db.Enum('threshold', 'pattern', 'composite', 'ml'), nullable=False)
    condition_json = db.Column(db.JSON, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    priority = db.Column(db.Integer, default=0)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class RuleResult(db.Model):
    __tablename__ = 'rule_results'
    
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(36), db.ForeignKey('transactions.id'), nullable=False)
    rule_id = db.Column(db.Integer, db.ForeignKey('fraud_rules.id'), nullable=False)
    is_triggered = db.Column(db.Boolean, nullable=False)
    risk_score = db.Column(db.Numeric(5, 4), default=0.0)
    details = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    transaction = db.relationship('Transaction', backref=db.backref('rule_results', lazy=True))
    rule = db.relationship('FraudRule', backref=db.backref('results', lazy=True))

@dataclass
class TransactionData:
    amount: float
    from_account: str
    to_account: str
    transaction_type: str
    timestamp: datetime
    correlation_id: str = None

class RuleEngine:
    def __init__(self):
        self.rules = []
        self.load_rules()
        self.ml_service_url = os.getenv('ML_MODEL_URL', 'http://localhost:5000/predict')
    
    def load_rules(self):
        """Загрузка правил из БД"""
        try:
            self.rules = FraudRule.query.filter_by(is_active=True).order_by(FraudRule.priority.desc()).all()
            logger.info(f"Loaded {len(self.rules)} active rules")
        except Exception as e:
            logger.error(f"Error loading rules: {str(e)}")
    
    def evaluate_threshold(self, transaction: TransactionData, condition: Dict) -> bool:
        """Оценка порогового правила"""
        field = condition.get('field')
        operator = condition.get('operator')
        value = condition.get('value')
        
        transaction_value = getattr(transaction, field, None)
        if transaction_value is None:
            return False
        
        if operator == '>':
            return float(transaction_value) > value
        elif operator == '>=':
            return float(transaction_value) >= value
        elif operator == '<':
            return float(transaction_value) < value
        elif operator == '<=':
            return float(transaction_value) <= value
        elif operator == '==':
            return float(transaction_value) == value
        elif operator == '!=':
            return float(transaction_value) != value
        
        return False
    
    def evaluate_composite(self, transaction: TransactionData, condition: Dict) -> bool:
        """Оценка составного правила"""
        operator = condition.get('operator')
        conditions = condition.get('conditions', [])
        
        if operator == 'AND':
            return all(self.evaluate_condition(transaction, cond) for cond in conditions)
        elif operator == 'OR':
            return any(self.evaluate_condition(transaction, cond) for cond in conditions)
        elif operator == 'NOT':
            return not self.evaluate_condition(transaction, conditions[0])
        
        return False
    
    def evaluate_pattern(self, transaction: TransactionData, condition: Dict) -> bool:
        """Оценка паттерна (серия малых транзакций)"""
        window_minutes = condition.get('window_minutes', 10)
        max_count = condition.get('max_count', 5)
        max_amount = condition.get('max_amount', 1000)
        
        # Поиск транзакций в временном окне
        start_time = transaction.timestamp - timedelta(minutes=window_minutes)
        
        recent_transactions = Transaction.query.filter(
            Transaction.from_account == transaction.from_account,
            Transaction.timestamp >= start_time,
            Transaction.timestamp <= transaction.timestamp,
            Transaction.amount <= max_amount
        ).count()
        
        return recent_transactions >= max_count
    
    def evaluate_ml_rule(self, transaction: TransactionData, condition: Dict) -> Dict:
        """Оценка ML правила"""
        try:
            features = {
                'amount': float(transaction.amount),
                'hour': transaction.timestamp.hour,
                'from_account': transaction.from_account,
                'to_account': transaction.to_account,
                'transaction_type': transaction.transaction_type
            }
            
            response = requests.post(
                self.ml_service_url,
                json=features,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                probability = result.get('probability', 0.0)
                threshold = condition.get('threshold', 0.8)
                
                return {
                    'is_triggered': probability >= threshold,
                    'risk_score': probability,
                    'details': {
                        'probability': probability,
                        'threshold': threshold,
                        'model_version': condition.get('model_version', 'v1.0')
                    }
                }
        except Exception as e:
            logger.error(f"ML service error: {str(e)}")
        
        return {'is_triggered': False, 'risk_score': 0.0, 'details': {}}
    
    def evaluate_condition(self, transaction: TransactionData, condition: Dict) -> bool:
        """Оценка отдельного условия"""
        condition_type = condition.get('type', 'threshold')
        
        if condition_type == 'threshold':
            return self.evaluate_threshold(transaction, condition)
        elif condition_type == 'composite':
            return self.evaluate_composite(transaction, condition)
        
        return False
    
    def process_transaction(self, transaction_data: TransactionData) -> List[Dict]:
        """Обработка транзакции всеми правилами"""
        results = []
        
        for rule in self.rules:
            try:
                start_time = time.time()
                
                if rule.rule_type == 'threshold':
                    is_triggered = self.evaluate_threshold(transaction_data, rule.condition_json)
                    details = {'condition': rule.condition_json}
                    risk_score = 1.0 if is_triggered else 0.0
                    
                elif rule.rule_type == 'pattern':
                    is_triggered = self.evaluate_pattern(transaction_data, rule.condition_json)
                    details = {'pattern': rule.condition_json}
                    risk_score = 1.0 if is_triggered else 0.0
                    
                elif rule.rule_type == 'composite':
                    is_triggered = self.evaluate_composite(transaction_data, rule.condition_json)
                    details = {'composite_condition': rule.condition_json}
                    risk_score = 1.0 if is_triggered else 0.0
                    
                elif rule.rule_type == 'ml':
                    ml_result = self.evaluate_ml_rule(transaction_data, rule.condition_json)
                    is_triggered = ml_result['is_triggered']
                    risk_score = ml_result['risk_score']
                    details = ml_result['details']
                
                processing_time = time.time() - start_time
                
                result = {
                    'rule_id': rule.id,
                    'rule_name': rule.name,
                    'is_triggered': is_triggered,
                    'risk_score': float(risk_score),
                    'details': details,
                    'processing_time': processing_time
                }
                
                results.append(result)
                
                logger.info(f"Rule {rule.name} evaluated: {is_triggered}", 
                           extra={'processing_time': processing_time})
                           
            except Exception as e:
                logger.error(f"Error evaluating rule {rule.name}: {str(e)}")
                continue
        
        return results

class NotificationService:
    def __init__(self):
        self.telegram_bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.smtp_server = os.getenv('SMTP_SERVER')
        self.smtp_port = os.getenv('SMTP_PORT', 587)
        self.email_from = os.getenv('EMAIL_FROM')
        self.email_password = os.getenv('EMAIL_PASSWORD')
    
    def send_telegram(self, message: str):
        """Отправка уведомления в Telegram"""
        if not self.telegram_bot_token or not self.telegram_chat_id:
            logger.warning("Telegram credentials not configured")
            return False
        
        try:
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Telegram notification failed: {str(e)}")
            return False
    
    def send_email(self, to_email: str, subject: str, message: str):
        """Отправка email уведомления"""
        # Реализация отправки email (упрощенная)
        logger.info(f"Would send email to {to_email}: {subject}")
        return True
    
    def send_webhook(self, url: str, payload: Dict):
        """Отправка webhook уведомления"""
        try:
            response = requests.post(url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Webhook notification failed: {str(e)}")
            return False
    
    def notify_fraud(self, transaction: Transaction, triggered_rules: List[Dict]):
        """Уведомление о мошеннической транзакции"""
        message = f"🚨 <b>Обнаружена подозрительная транзакция</b>\n\n"
        message += f"💳 ID: {transaction.correlation_id}\n"
        message += f"💰 Сумма: {transaction.amount}\n"
        message += f"👤 От: {transaction.from_account}\n"
        message += f"👥 Кому: {transaction.to_account}\n"
        message += f"🕒 Время: {transaction.timestamp}\n\n"
        message += f"🔍 Сработавшие правила:\n"
        
        for rule in triggered_rules:
            message += f"  • {rule['rule_name']} (риск: {rule['risk_score']:.2f})\n"
        
        # Сохранение в БД
        notification = Notification(
            transaction_id=transaction.id,
            channel='telegram',
            message=message,
            status='pending'
        )
        db.session.add(notification)
        db.session.commit()
        
        # Отправка
        if self.send_telegram(message):
            notification.status = 'sent'
        else:
            notification.status = 'failed'
        
        db.session.commit()

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(36), db.ForeignKey('transactions.id'), nullable=False)
    channel = db.Column(db.Enum('email', 'telegram', 'webhook'), nullable=False)
    status = db.Column(db.Enum('pending', 'sent', 'failed'), default='pending')
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    transaction = db.relationship('Transaction', backref=db.backref('notifications', lazy=True))

# Инициализация сервисов
rule_engine = RuleEngine()
notification_service = NotificationService()
worker_pool = ThreadPoolExecutor(max_workers=10)

# DELETED: Flask app not used in Django-based service
# @app.route('/api/transactions', methods=['POST'])
# def create_transaction():
#     """Эндпоинт для создания транзакции"""
#     start_time = time.time()
#     correlation_id = request.headers.get('X-Correlation-ID', str(uuid.uuid4()))
    
#     # Установка correlation_id для логирования
#     threading.current_thread().correlation_id = correlation_id
    
#     try:
#         data = request.get_json()
        
#         # Валидация
#         required_fields = ['amount', 'from_account', 'to_account', 'transaction_type']
#         for field in required_fields:
#             if field not in data:
#                 return jsonify({
#                     'error': f'Missing required field: {field}',
#                     'correlation_id': correlation_id
#                 }), 400
        
#         # Проверка суммы
#         amount = float(data['amount'])
#         if amount <= 0:
#             return jsonify({
#                 'error': 'Amount must be positive',
#                 'correlation_id': correlation_id
#             }), 400
        
#         # Проверка timestamp
#         timestamp = datetime.fromisoformat(data.get('timestamp', datetime.utcnow().isoformat()))
#         if timestamp > datetime.utcnow() + timedelta(minutes=5):
#             return jsonify({
#                 'error': 'Transaction timestamp cannot be in the future',
#                 'correlation_id': correlation_id
#             }), 400
        
#         # Создание транзакции
#         transaction = Transaction(
#             id=str(uuid.uuid4()),
#             correlation_id=correlation_id,
#             amount=amount,
#             from_account=data['from_account'],
#             to_account=data['to_account'],
#             transaction_type=data['transaction_type'],
#             timestamp=timestamp
#         )
        
#         db.session.add(transaction)
#         db.session.commit()
        
#         # Помещение в очередь
#         transaction_data = TransactionData(
#             amount=amount,
#             from_account=data['from_account'],
#             to_account=data['to_account'],
#             transaction_type=data['transaction_type'],
#             timestamp=timestamp,
#             correlation_id=correlation_id
#         )
        
#         redis_client.rpush('transaction_queue', json.dumps({
#             'transaction_id': transaction.id,
#             'data': transaction_data.__dict__
#         }))
        
#         processing_time = time.time() - start_time
        
#         logger.info("Transaction created and queued", extra={
#             'transaction_id': transaction.id,
#             'processing_time': processing_time
#         })
        
#         return jsonify({
#             'transaction_id': transaction.id,
#             'correlation_id': correlation_id,
#             'status': 'queued',
#             'message': 'Transaction accepted for processing'
#         }), 202
        
#     except Exception as e:
#         logger.error(f"Error creating transaction: {str(e)}")
#         return jsonify({
#             'error': 'Internal server error',
#             'correlation_id': correlation_id
#         }), 500

# DELETED: Flask app not used in Django-based service
# @app.route('/api/transactions/<transaction_id>', methods=['GET'])
# def get_transaction(transaction_id):
#     """Получение информации о транзакции"""
#     transaction = Transaction.query.get(transaction_id)
#     if not transaction:
#         return jsonify({'error': 'Transaction not found'}), 404
    
#     rule_results = RuleResult.query.filter_by(transaction_id=transaction_id).all()
    
#     return jsonify({
#         'transaction': {
#             'id': transaction.id,
#             'correlation_id': transaction.correlation_id,
#             'amount': float(transaction.amount),
#             'from_account': transaction.from_account,
#             'to_account': transaction.to_account,
#             'transaction_type': transaction.transaction_type,
#             'timestamp': transaction.timestamp.isoformat(),
#             'status': transaction.status
#         },
#         'rule_results': [
#             {
#                 'rule_name': result.rule.name,
#                 'is_triggered': result.is_triggered,
#                 'risk_score': float(result.risk_score),
#                 'details': result.details
#             } for result in rule_results
#         ]
#     })

@app.route('/api/rules', methods=['GET'])
def get_rules():
    """Получение списка правил"""
    rules = FraudRule.query.all()
    
    return jsonify([
        {
            'id': rule.id,
            'name': rule.name,
            'rule_type': rule.rule_type,
            'condition_json': rule.condition_json,
            'is_active': rule.is_active,
            'priority': rule.priority,
            'description': rule.description
        } for rule in rules
    ])

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Получение статистики"""
    total_transactions = Transaction.query.count()
    processed_transactions = Transaction.query.filter_by(status='processed').count()
    fraud_transactions = Transaction.query.filter_by(status='fraud').count()
    reviewed_transactions = Transaction.query.filter_by(status='reviewed').count()
    
    return jsonify({
        'total_transactions': total_transactions,
        'processed': processed_transactions,
        'fraud': fraud_transactions,
        'reviewed': reviewed_transactions
    })

def process_transaction_worker():
    """Воркер для обработки транзакций из очереди"""
    while True:
        try:
            # Блокирующее получение из очереди
            queue_data = redis_client.blpop('transaction_queue', timeout=30)
            if not queue_data:
                continue
            
            data = json.loads(queue_data[1])
            transaction_id = data['transaction_id']
            transaction_data_dict = data['data']
            
            # Установка correlation_id для логирования
            threading.current_thread().correlation_id = transaction_data_dict.get('correlation_id', 'unknown')
            
            logger.info("Processing transaction from queue")
            
            # Получение транзакции из БД
            transaction = Transaction.query.get(transaction_id)
            if not transaction:
                logger.error(f"Transaction {transaction_id} not found in database")
                continue
            
            # Преобразование в TransactionData
            transaction_data = TransactionData(**transaction_data_dict)
            transaction_data.timestamp = datetime.fromisoformat(transaction_data_dict['timestamp'])
            
            # Обработка правилами
            results = rule_engine.process_transaction(transaction_data)
            
            # Сохранение результатов
            triggered_rules = []
            for result in results:
                rule_result = RuleResult(
                    transaction_id=transaction_id,
                    rule_id=result['rule_id'],
                    is_triggered=result['is_triggered'],
                    risk_score=result['risk_score'],
                    details=result['details']
                )
                db.session.add(rule_result)
                
                if result['is_triggered']:
                    triggered_rules.append(result)
            
            # Обновление статуса транзакции
            if triggered_rules:
                transaction.status = 'fraud'
                # Отправка уведомлений
                notification_service.notify_fraud(transaction, triggered_rules)
            else:
                transaction.status = 'processed'
            
            db.session.commit()
            
            logger.info(f"Transaction processed: {transaction.status}")
            
        except Exception as e:
            logger.error(f"Error in transaction worker: {str(e)}")
            time.sleep(1)

if __name__ == '__main__':
    # Запуск воркеров в фоновом режиме
    for i in range(3):  # 3 воркера
        worker_pool.submit(process_transaction_worker)
    
    # DELETED: Flask app not used in Django-based service
    # app.run(host='0.0.0.0', port=8000, debug=False)